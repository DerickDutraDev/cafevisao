import io
import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


@lru_cache(maxsize=2)
def load_model(directory):
    labels = json.loads((directory / "labels.json").read_text(encoding="utf8"))
    if not isinstance(labels, list) or not labels or any(
        not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k].strip()
                                          for k in ("name", "recommendation")) for item in labels
    ):
        raise ValueError("Catálogo inválido")
    return ort.InferenceSession(str(directory / "model.onnx"), providers=["CPUExecutionProvider"]), labels


def interpret(scores, labels, threshold):
    if (scores.shape != (1, len(labels)) or not np.isfinite(scores).all()
            or scores.min() < 0 or scores.max() > 1 or not np.isclose(scores.sum(), 1, atol=0.001)
            or not 0 <= threshold <= 1):
        raise ValueError("Probabilidades ou limiar inválidos")
    index = int(scores.argmax())
    confidence = float(scores[0, index])
    if confidence < threshold:
        score = f"{confidence:.1%}".replace(".", ",")
        cutoff = f"{threshold * 100:g}%".replace(".", ",")
        explanation = (f"A hipótese com maior pontuação foi {labels[index]['name']} ({score}), "
                       f"abaixo do limiar de {cutoff}. Fotografe novamente a região da folha "
                       "com iluminação uniforme e consulte um agrônomo.")
        return ("inconclusive", None, confidence, explanation)
    label = labels[index]
    return ("completed", label["name"], confidence, label["recommendation"])


def classify(data, species):
    directory = Path(os.getenv("MODEL_DIR", "/models")) / species
    session, labels = load_model(directory)
    node = session.get_inputs()[0]
    _, channels, height, width = node.shape
    if channels != 3 or not all(isinstance(n, int) and 0 < n <= 2048 for n in (height, width)):
        raise ValueError("Entrada ONNX incompatível")
    with Image.open(io.BytesIO(data)) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        if session.get_modelmeta().custom_metadata_map.get("preprocessing") == "huyt-arabica-v1":
            w, h = rgb.size
            size = (256, 256*h//w) if w <= h else (256*w//h, 256)
            # torchvision CenterCrop uses round for half-pixel offsets.
            left, top = (round((n - 224) / 2) for n in size)
            # PIL resize(box=...) would use different edge handling. Reject extreme
            # aspect ratios before allocating the canonical intermediate image.
            if max(size) > 8192:
                raise ValueError("Proporção de imagem incompatível")
            rgb = rgb.resize(size, Image.Resampling.BICUBIC).crop((left, top, left+224, top+224))
        else:
            rgb = rgb.resize((width, height), Image.Resampling.BILINEAR)
        tensor = np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1)[None] / 255
    scores = session.run(None, {node.name: tensor})[0]
    return interpret(scores, labels, float(os.getenv("MODEL_CONFIDENCE_THRESHOLD", "0.75")))
