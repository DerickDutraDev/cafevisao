"""Exporta os pesos públicos de Huyt e verifica a equivalência com timm."""
import hashlib
import io
import json
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
from PIL import Image
import timm
import torch
from safetensors.torch import load_file
from torchvision import transforms

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "models/arabica"
REVISION = "252d26841543befab22880876f8ca91543230aab"
SOURCE = "https://huggingface.co/Huyt/arabica-coffee-leaf-disease-efficientnet-b0"
DIGEST = "f7ed56b648687886f327e536dc7805ca224b5bf62bfe415d8febfb096049286f"


class Export(torch.nn.Module):
    def __init__(self, model, config):
        super().__init__()
        self.model = model
        for key in ("mean", "std"):
            self.register_buffer(key, torch.tensor(config[key]).reshape(1, 3, 1, 1))

    def forward(self, image):
        return self.model((image - self.mean) / self.std).softmax(dim=1)


def main():
    torch.set_num_threads(2)
    sys.path.insert(0, str(ROOT / "ml-worker"))
    from inference import classify, load_model
    with tempfile.TemporaryDirectory(dir=DIRECTORY) as tmp:
        stage = Path(tmp) / "arabica"
        stage.mkdir()
        weights = stage / "weights.safetensors"
        base = f"{SOURCE}/resolve/{REVISION}/"
        urllib.request.urlretrieve(base + "model.safetensors", weights)
        if hashlib.sha256(weights.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("SHA-256 incompatível")
        with urllib.request.urlopen(base + "config.json") as response:
            config = json.load(response)
        cfg = config["pretrained_cfg"]
        labels = json.loads((DIRECTORY / "labels.json").read_text(encoding="utf8"))
        if config["label_names"] != [item["source"] for item in labels]:
            raise ValueError("Ordem de classes incompatível")
        model = timm.create_model(config["architecture"], num_classes=len(labels)).eval()
        model.load_state_dict(load_file(weights))
        output = stage / "model.onnx"
        torch.onnx.export(Export(model, cfg).eval(), torch.zeros(1, 3, 224, 224), str(output),
                          input_names=["rgb"], output_names=["probabilities"], opset_version=17,
                          dynamo=False)
        graph = onnx.load(output)
        onnx.helper.set_model_props(graph, {"preprocessing": "huyt-arabica-v1", "source": SOURCE,
                                            "revision": REVISION, "license": "CC-BY-4.0"})
        onnx.checker.check_model(graph)
        onnx.save(graph, output)
        (stage / "labels.json").write_text(json.dumps(labels), encoding="utf8")
        os.environ.update(MODEL_DIR=tmp, MODEL_CONFIDENCE_THRESHOLD="0")
        reference = timm.data.create_transform(**timm.data.resolve_data_config(cfg, model=model))
        session = ort.InferenceSession(str(output), providers=["CPUExecutionProvider"])
        images = []
        for height, width in [(163, 251), (251, 163), (224, 224)]:
            pixels = np.random.default_rng(42).integers(0, 256, (height, width, 3), dtype=np.uint8)
            images.append(Image.fromarray(pixels))
        if len(sys.argv) > 1:
            with Image.open(sys.argv[1]) as sample:
                images.append(sample.convert("RGB"))
        for image in images:
            width, height = image.size
            data = io.BytesIO()
            image.save(data, "PNG")
            with torch.inference_mode():
                expected = model(reference(image)[None]).softmax(1).numpy()
            resized = transforms.Compose(reference.transforms[:2])(image)
            tensor = transforms.ToTensor()(resized)[None].numpy()
            actual = session.run(None, {"rgb": tensor})[0]
            np.testing.assert_allclose(actual, expected, atol=1e-4, rtol=1e-4)
            _, name, probability, _ = classify(data.getvalue(), "arabica")
            assert name == labels[int(expected.argmax())]["name"]
            np.testing.assert_allclose(probability, expected.max(), atol=1e-4)
            print(f"{width}x{height}: classe {name}, confiança {probability:.8f}, erro máximo {abs(actual-expected).max():.2g}")
        del session
        load_model.cache_clear()
        output.replace(DIRECTORY / "model.onnx")


if __name__ == "__main__":
    main()
