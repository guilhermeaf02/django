# relatorio_categorias.py
# pip install reportlab

import datetime
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from reportlab.pdfgen.canvas import Canvas

# --------------------------------------------
# Dados de exemplo (substituir pelos vindos do Django depois)
# --------------------------------------------
CATEGORIAS = [
    "Energia", "Salário", "Internet", "Aluguel",
    "Condomínio", "IPVA", "IPTU", "Água", "Telefone",
    "Combustível", "Mercado", "Saúde", "Educação",
    "Transporte", "Assinaturas", "Lazer", "Manutenção",
]


# --------------------------------------------
# Configurações gerais do PDF
# --------------------------------------------
PAGE_SIZE = A4
MARGIN_L = 2 * cm
MARGIN_R = 2 * cm
MARGIN_T = 2 * cm
MARGIN_B = 2 * cm
TITLE = "Relatório de Categorias"
EMISSAO = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
ARQUIVO_SAIDA = "relatorio_categorias.pdf"
NOME_SISTEMA = "Sistema Financeiro"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCenter", parent=styles["Title"], alignment=1))
styles.add(ParagraphStyle(name="SmallRight", parent=styles["Normal"], fontSize=9, alignment=2))
styles.add(ParagraphStyle(name="SmallLeft", parent=styles["Normal"], fontSize=9, alignment=0))


# --------------------------------------------
# Cabeçalho e rodapé
# --------------------------------------------
def cabecalho_rodape(canvas: Canvas, doc):
    canvas.saveState()
    width, height = PAGE_SIZE

    # Cabeçalho (linha + título pequeno)
    canvas.setStrokeColorRGB(0.2, 0.2, 0.2)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN_L, height - MARGIN_T + 0.5*cm, width - MARGIN_R, height - MARGIN_T + 0.5*cm)

    canvas.setFont("Helvetica", 9)
    canvas.drawString(MARGIN_L, height - MARGIN_T + 0.7*cm, NOME_SISTEMA)
    canvas.drawRightString(width - MARGIN_R, height - MARGIN_T + 0.7*cm, f"Emitido em: {EMISSAO}")

    # Rodapé (linha + paginação)
    canvas.line(MARGIN_L, MARGIN_B - 0.5*cm, width - MARGIN_R, MARGIN_B - 0.5*cm)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(MARGIN_L, MARGIN_B - 0.9*cm, NOME_SISTEMA)
    page_txt = f"Página {doc.page}"
    canvas.drawRightString(width - MARGIN_R, MARGIN_B - 0.9*cm, page_txt)

    canvas.restoreState()


# --------------------------------------------
# Monta a tabela de categorias
# --------------------------------------------
def imprime_tabela(categorias: list[str]):
    # Monta dados com numeração
    data = [["#", "Categoria"]]
    for idx, nome in enumerate(categorias, start=1):
        data.append([idx, nome])

    # Larguras de colunas
    col_widths = [2*cm, 14*cm]

    # Estilo da tabela
    table_style = TableStyle([
        # Cabeçalho
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),

        # Corpo
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("ALIGN", (0, 1), (0, -1), "CENTER"),
        ("ALIGN", (1, 1), (1, -1), "LEFT"),

        # Grid
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),

        # Padding
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ])

    # Zebra stripes nas linhas do corpo
    for row in range(1, len(data)):
        if row % 2 == 0:
            table_style.add("BACKGROUND", (0, row), (-1, row), colors.whitesmoke)

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(table_style)
    return table


# --------------------------------------------
# Monta o conteúdo do documento
# --------------------------------------------
def gerar_conteudo_relatorio(categorias: list[str]):
    story = []
    story.append(Paragraph(TITLE, styles["TitleCenter"]))
    story.append(Spacer(1, 0.6*cm))

    # Bloco de “filtros/escopo” (ajuste conforme necessidade)
    story.append(Spacer(1, 0.3*cm))

    # Tabela de categorias
    story.append(imprime_tabela(categorias))

    # (Exemplo de quebra forçada caso queira inserir mais sessões)
    # story.append(PageBreak())
    # story.append(Paragraph("Outra seção", styles["Heading2"]))
    # ...

    return story


# --------------------------------------------
# Funções públicas para gerar PDF
# --------------------------------------------
def gerar_pdf_arquivo(categorias: list[str] = None, output_path: str = ARQUIVO_SAIDA):
    """
    Gera e salva o PDF em disco (modo script).
    """
    categorias = categorias or CATEGORIAS
    doc = SimpleDocTemplate(
        output_path,
        pagesize=PAGE_SIZE,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title=TITLE,
        author=NOME_SISTEMA,
        subject=TITLE,
    )
    story = gerar_conteudo_relatorio(categorias)
    doc.build(story, onFirstPage=cabecalho_rodape, onLaterPages=cabecalho_rodape)
    return output_path


def gerar_pdf_bytes(categorias: list[str] = None) -> bytes:
    """
    Gera o PDF e retorna os bytes (para usar no Django com HttpResponse/FileResponse).
    """
    categorias = categorias or CATEGORIAS
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=PAGE_SIZE,
        leftMargin=MARGIN_L,
        rightMargin=MARGIN_R,
        topMargin=MARGIN_T,
        bottomMargin=MARGIN_B,
        title=TITLE,
        author=NOME_SISTEMA,
        subject=TITLE,
    )
    story = gerar_conteudo_relatorio(categorias)
    doc.build(story, onFirstPage=cabecalho_rodape, onLaterPages=cabecalho_rodape)
    buf.seek(0)
    return buf.getvalue()


if __name__ == "__main__":
    path = gerar_pdf_arquivo()
    print(f"PDF gerado em: {path}")


