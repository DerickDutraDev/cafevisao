import io
from zoneinfo import ZoneInfo
from xml.sax.saxutils import escape

from PIL import Image as PILImage, ImageOps
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def render_report(row):
    stream = io.BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4, leftMargin=46, rightMargin=46,
                            topMargin=105, bottomMargin=64, title="CaféVisão | Análise foliar")
    green, muted = "#204a37", "#52645a"

    def paragraph(text, size=11, color=green, font="Helvetica"):
        style = ParagraphStyle("report", fontName=font, fontSize=size, leading=size * 1.4,
                               textColor=colors.HexColor(color))
        return Paragraph(escape(str(text)), style)

    def frame(canvas, document):
        width, height = A4
        canvas.setFillColor(colors.HexColor(green))
        canvas.rect(0, height-77, width, 77, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Times-Bold", 26)
        canvas.drawString(46, height-48, "CaféVisão")
        canvas.setFont("Helvetica", 10)
        canvas.drawRightString(width-46, height-44, "RELATÓRIO DE TRIAGEM FOLIAR")
        canvas.setFillColor(colors.HexColor(muted))
        canvas.setFont("Helvetica", 9)
        canvas.drawString(46, 34, "CaféVisão   /   Triagem experimental")
        canvas.drawRightString(width-46, 34, str(document.page))

    score = f"{row['confidence'] * 100:.1f}%".replace(".", ",")
    inconclusive = row["status"] == "inconclusive"
    result = "Inconclusivo" if inconclusive else row["diagnosis"]
    decision = ("A maior pontuação ficou abaixo do limiar de classificação."
                if inconclusive else "A classe indicada atingiu o limiar de classificação.")
    summary = Table([[paragraph("RESULTADO DA TRIAGEM", 9), paragraph("MAIOR PONTUAÇÃO", 9)],
                     [paragraph(result, 23, font="Times-Bold"), paragraph(score, 22)]],
                    colWidths=[doc.width*.66, doc.width*.34])
    summary.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fbefda" if inconclusive else "#eaf2e9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("TOPPADDING", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 12), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))
    date = row["created_at"].astimezone(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M")
    species = {"arabica": "Arábica", "conilon": "Conilon"}.get(row["species"], row["species"])
    ph = str(row["soil_ph"]).replace(".", ",") if row["soil_ph"] is not None else "Sem registro"
    story = [summary, Spacer(1, 12), paragraph(decision), Spacer(1, 16),
             paragraph("Interpretação e orientação", 18, font="Times-Bold"),
             paragraph(row["recommendation"]), Spacer(1, 18), paragraph("Dados da amostra", 18, font="Times-Bold"),
             paragraph(f"{species}   |   pH do solo: {ph}"), paragraph(f"Envio: {date} (Brasília)"),
             paragraph(f"Identificador: {row['id']}", 9, muted), Spacer(1, 14)]
    with PILImage.open(io.BytesIO(row["image"])) as original:
        thumb = ImageOps.exif_transpose(original).convert("RGB")
        thumb.thumbnail((900, 540))
        jpeg = io.BytesIO()
        thumb.save(jpeg, "JPEG", quality=85)
        scale = min(doc.width / thumb.width, 166 / thumb.height)
        story.extend([Image(jpeg, width=thumb.width*scale, height=thumb.height*scale, hAlign="LEFT"),
                      paragraph("Fotografia enviada", 9, muted)])
    story.extend([Spacer(1, 14), paragraph("A pontuação expressa a preferência do modelo entre as classes avaliadas. Confirme a hipótese com um agrônomo.", 10, muted)])
    doc.build(story, onFirstPage=frame, onLaterPages=frame)
    return stream.getvalue()
