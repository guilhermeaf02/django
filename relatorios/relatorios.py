import reportlab
import io
from reportlab.pdfgen import canvas

categorias = [ "Energia", "Salario","Internet", "Aluguel",
                "Condominio","IPVA","IPTU"]
              

def gerar_relatorio():
    pdf = canvas.Canvas("relatorio-categorias.pdf")
    pdf.setTitle("Relatório de Categorias")
    pdf.drawString(200,700, 'Categoria  | Nome Categoria')
    pdf.setFont("Helvetica-Oblique",14)

    x = 200
    y = 700
    for item in categorias:
        x = x + 30
        y = y + 30
        print(item)
        pdf.drawString(x,y, '{}'.format(item))
        print('{}'.format(item))

    pdf.showPage()
    pdf.save()

if __name__ =="__main__":
    gerar_relatorio()