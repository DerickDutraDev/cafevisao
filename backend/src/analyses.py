import asyncio
import io
import json
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.encoders import jsonable_encoder
from fastapi.responses import Response, StreamingResponse
from PIL import Image, UnidentifiedImageError
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate
from xml.sax.saxutils import escape

from . import store
from .security import current_user

router = APIRouter(prefix="/analyses", tags=["Análises"])
MAX_BYTES = 8 * 1024 * 1024


def validate_image(data):
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "A imagem excede 8 MiB.")
    try:
        with Image.open(io.BytesIO(data)) as image:
            if image.format not in {"JPEG", "PNG"} or image.width * image.height > 16000000:
                raise HTTPException(422, "Use JPEG ou PNG de até 16 megapixels.")
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise HTTPException(422, "Imagem inválida.") from exc


@router.post("", status_code=202)
def submit(image: UploadFile = File(), species: Literal["arabica", "conilon"] = Form(),
           soil_ph: float | None = Form(None, ge=0, le=14), owner: UUID = Depends(current_user)):
    data = image.file.read(MAX_BYTES + 1)
    validate_image(data)
    return store.create_analysis(uuid4(), owner, species, soil_ph, data)


@router.get("")
def history(owner: UUID = Depends(current_user), offset: int = Query(0, ge=0),
            limit: int = Query(25, ge=1, le=100)):
    return store.history(owner, offset, limit)


@router.get("/{identifier}")
def analysis(identifier: UUID, owner: UUID = Depends(current_user)):
    row = store.lookup(owner, identifier)
    if row is None:
        raise HTTPException(404, "Análise inexistente.")
    return row


@router.get("/{identifier}/events")
async def events(identifier: UUID, owner: UUID = Depends(current_user)):
    first = await asyncio.to_thread(analysis, identifier, owner)

    async def stream():
        row = first
        while True:
            yield "data: " + json.dumps(jsonable_encoder(row)) + "\n\n"
            if row["status"] != "pending":
                return
            await asyncio.sleep(2)
            row = await asyncio.to_thread(analysis, identifier, owner)

    return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})


@router.get("/{identifier}/report")
def report(identifier: UUID, owner: UUID = Depends(current_user)):
    row = analysis(identifier, owner)
    if row["status"] not in ("completed", "inconclusive"):
        raise HTTPException(409, "Relatório disponível após a inferência.")
    output = io.BytesIO()
    styles = getSampleStyleSheet()
    story = [Paragraph("CaféVisão | Relatório de análise", styles["Title"])]
    story.append(Paragraph("Triagem experimental de imagem. Confirme a hipótese com um agrônomo.", styles["BodyText"]))
    for label, value in [("Identificação", identifier), ("Data", row["created_at"]),
                         ("Espécie", row["species"]), ("pH do solo", row["soil_ph"]),
                         ("Resultado", row["diagnosis"] or "Inconclusivo"),
                         ("Confiança", f"{row['confidence']:.1%}"),
                         ("Orientação", row["recommendation"])]:
        story.append(Paragraph(f"<b>{label}</b> · {escape(str(value if value is not None else 'Sem registro'))}", styles["BodyText"]))
    SimpleDocTemplate(output).build(story)
    return Response(output.getvalue(), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="cafevisao-{identifier}.pdf"'})
