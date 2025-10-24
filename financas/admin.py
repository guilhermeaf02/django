from django.contrib import admin
from io import BytesIO
from .models import Categoria, Conta, LancamentoFinanceiro
from .relatorios.relatorio_categorias import gerar_pdf_bytes
from django.urls import path
from django.http import FileResponse
from django.db.models import Sum,Case, When, DecimalField
from django.http import JsonResponse

admin.site.site_header = "Projeto Finanças"
admin.site.site_title = "Projeto Finanças"
admin.site.index_title = "Bem vindo ao Projeto de Finanças"

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nome")
    search_fields = ("nome",)
    change_list_template = "admin/financas/categoria_change_list.html"  # <- NOVO

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            # botão da LISTA (sem pk)
            path(
                "gerar-pdf-list/",
                self.admin_site.admin_view(self.gerar_pdf_da_lista),
                name="financas_categoria_gerar_pdf_list",
            ),
        ]
        return custom + urls

    def gerar_pdf_da_lista(self, request):
        """
        Gera o PDF a partir do queryset filtrado na LISTA.
        Respeita busca, filtros laterais, ordenação, etc.
        """
        # pega o queryset exatamente como a list view está mostrando
        cl = self.get_changelist_instance(request)
        qs = cl.get_queryset(request)

        # monte a lista de nomes (ou agregue como preferir)
        nomes = list(qs.values_list("nome", flat=True).order_by("nome"))

        pdf_bytes = gerar_pdf_bytes(nomes)
        return FileResponse(BytesIO(pdf_bytes), filename="relatorio_categorias.pdf")   

admin.site.register(Conta)

@admin.register(LancamentoFinanceiro)
class LancamentoFinanceiroAdmin(admin.ModelAdmin):
    list_display = ("data", "conta", "categoria",  "valor")
    list_filter  = ("data", "conta", "categoria")
    search_fields = ("conta__nome", "categoria__nome")
    date_hierarchy = "data"

    # <- usa um template custom da LISTA
    change_list_template = "admin/financas/lancamentofinanceiro_change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            # endpoint JSON para o gráfico (respeita filtros)
            path(
                "grafico-contas/",
                self.admin_site.admin_view(self.chart_contas_view),
                name="financas_lancamentofinanceiro_chart_data",
            ),
        ]
        return custom + urls

    def chart_contas_view(self, request):
        """
        Retorna JSON com totais por CONTA para os registros filtrados na lista atual.
        """
        # pega exatamente o queryset que a list view está usando (com filtros e busca)
        cl = self.get_changelist_instance(request)
        qs = cl.get_queryset(request)

        # agrega por Conta (Crédito x Débito)
        agg = (
            qs.values("conta__nome")
              .annotate(
                  creditos=Sum(Case(
                      When(credito_debito="C", then="valor"),
                      default=0,
                      output_field=DecimalField(max_digits=14, decimal_places=2)
                  )),
                  debitos=Sum(Case(
                      When(credito_debito="D", then="valor"),
                      default=0,
                      output_field=DecimalField(max_digits=14, decimal_places=2)
                  )),
              )
              .order_by("conta__nome")
        )

        labels = []
        dados_creditos = []
        dados_debitos  = []

        for row in agg:
            labels.append(row["conta__nome"] or "—")
            dados_creditos.append(float(row["creditos"] or 0))
            dados_debitos.append(float(row["debitos"]  or 0))

        payload = {
            "labels": labels,
            "datasets": {
                "creditos": dados_creditos,
                "debitos":  dados_debitos,
            }
        }
        return JsonResponse(payload, safe=False)

