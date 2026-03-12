from django.utils.html import format_html
from django.urls import reverse, path
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import Avaliado, Avaliacao, RelatorioGerado

import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import io
import base64
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import os
from django.conf import settings
from django.contrib import admin


@admin.register(Avaliado)
class AvaliadoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'email', 'altura', 'sexo', 'idade_display', 'total_avaliacoes', 'ultima_avaliacao_display', 'ativo']
    list_filter = ['sexo', 'ativo', 'criado_em']
    search_fields = ['nome', 'email']
    readonly_fields = ['criado_em', 'atualizado_em']
    fieldsets = (
        ('Informações Pessoais', {
            'fields': ('nome', 'email', 'telefone', 'data_nascimento', 'altura', 'sexo')
        }),
        ('Observações', {
            'fields': ('observacoes',)
        }),
        ('Status', {
            'fields': ('ativo',)
        }),
        ('Metadados', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        })
    )
    
    def idade_display(self, obj):
        idade = obj.idade
        return f"{idade} anos" if idade else "N/A"
    idade_display.short_description = "Idade"
    
    def total_avaliacoes(self, obj):
        total = obj.get_total_avaliacoes()
        if total > 0:
            url = reverse('admin:avaliacoes_avaliacao_changelist') + f'?avaliado__id__exact={obj.id}'
            return format_html('<a href="{}">{} avaliações</a>', url, total)
        return "0 avaliações"
    total_avaliacoes.short_description = "Total de Avaliações"
    
    def ultima_avaliacao_display(self, obj):
        ultima = obj.get_ultima_avaliacao()
        if ultima:
            return f"Avaliação {ultima.numero_avaliacao} - {ultima.data_avaliacao.strftime('%d/%m/%Y')}"
        return "Nenhuma avaliação"
    ultima_avaliacao_display.short_description = "Última Avaliação"



@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = [
        'avaliado', 'numero_avaliacao', 'data_avaliacao',
        'peso_atual', 'imc', 'percentual_gordura', 'massa_muscular',
        'acoes'
    ]
    readonly_fields = [
        'numero_avaliacao', 'imc', 'rcq', 'percentual_gordura',
        'massa_gorda', 'massa_livre_gordura', 'massa_muscular',
        'massa_residual', 'massa_ossea', 'soma_dobras', 'todas_dobras',
        'criado_em', 'atualizado_em', 'comparacao_display'
    ]
    fieldsets = (
        ('Identificação', {
            'fields': ('avaliado', 'numero_avaliacao', 'data_avaliacao')
        }),
        ('Dados Básicos', {
            'fields': ('peso_atual', 'altura')
        }),
        ('Dobras Cutâneas', {
            'fields': (
                'subscapular', 'tricipital', 'bicipital', 'peitoral',
                'axilar_media', 'supra_iliaca', 'abdominal', 'coxa', 'panturrilha'
            )
        }),
        ('Perimetria', {
            'fields': (
                'ombro', 'torax', 'cintura', 'abdomen', 'quadril',
                'braco_direito', 'braco_esquerdo', 'antebraco_direito', 'antebraco_esquerdo',
                'coxa_direita', 'coxa_esquerda', 'panturrilha_direita', 'panturrilha_esquerda'
            )
        }),
        ('Resultados Calculados', {
            'fields': (
                'soma_dobras', 'todas_dobras', 'imc', 'rcq', 'percentual_gordura',
                'massa_gorda', 'massa_livre_gordura', 'massa_residual',
                'massa_ossea', 'massa_muscular'
            )
        }),
        ('Comparação com Avaliação Anterior', {
            'fields': ('comparacao_display',)
        }),
        ('Arquivo e Observações', {
            'fields': ('arquivo_pdf', 'observacoes')
        }),
        ('Metadados', {
            'fields': ('criado_em', 'atualizado_em')
        })
    )
    search_fields = ['avaliado__nome']
    list_filter = ['data_avaliacao']
    date_hierarchy = 'data_avaliacao'

    def comparacao_display(self, obj):
        comparacao = obj.get_comparacao_anterior()
        if not comparacao:
            return "Esta é a primeira avaliação."
        html = "<table style='width:100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #f0f0f0;'>"
        html += "<th style='border: 1px solid #ddd; padding: 8px;'>Métrica</th>"
        html += "<th style='border: 1px solid #ddd; padding: 8px;'>Anterior</th>"
        html += "<th style='border: 1px solid #ddd; padding: 8px;'>Atual</th>"
        html += "<th style='border: 1px solid #ddd; padding: 8px;'>Diferença</th>"
        html += "</tr>"
        for metrica, dados in comparacao.items():
            diferenca = dados['diferenca']
            cor = 'green' if diferenca > 0 and metrica == 'massa_muscular' else 'red' if diferenca > 0 else 'green'
            if metrica == 'gordura' and diferenca < 0:
                cor = 'green'
            elif metrica == 'peso':
                cor = 'blue'
            html += f"<tr><td style='border: 1px solid #ddd; padding: 8px;'>{metrica.replace('_', ' ').title()}</td>"
            html += f"<td style='border: 1px solid #ddd; padding: 8px;'>{dados['anterior']:.2f}</td>"
            html += f"<td style='border: 1px solid #ddd; padding: 8px;'>{dados['atual']:.2f}</td>"
            html += f"<td style='border: 1px solid #ddd; padding: 8px; color: {cor};'>{diferenca:+.2f}</td></tr>"
        html += "</table>"
        return format_html(html)

    def acoes(self, obj):
        url = reverse('admin:gerar_relatorio_individual', args=[obj.pk])
        return format_html('<a class="button" href="{}">Gerar PDF</a>', url)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('gerar-relatorio/<int:avaliacao_id>/', self.admin_site.admin_view(self.gerar_relatorio_individual), name='gerar_relatorio_individual'),
        ]
        return custom_urls + urls

    def gerar_relatorio_individual(self, request, avaliacao_id):
        avaliacao = get_object_or_404(Avaliacao, pk=avaliacao_id)
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="relatorio_{avaliacao.avaliado}_avaliacao_{avaliacao.numero_avaliacao}.pdf"'
        doc = SimpleDocTemplate(response, pagesize=A4)
        styles = getSampleStyleSheet()
        story = [Paragraph(f"Relatório - Avaliação {avaliacao.numero_avaliacao}", styles['Heading1'])]
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"Peso: {avaliacao.peso_atual} kg", styles['Normal']))
        story.append(Paragraph(f"IMC: {avaliacao.imc}", styles['Normal']))
        story.append(Paragraph(f"Gordura Corporal: {avaliacao.percentual_gordura}%", styles['Normal']))
        story.append(Paragraph(f"Massa Muscular: {avaliacao.massa_muscular} kg", styles['Normal']))
        story.append(Spacer(1, 12))
        doc.build(story)
        return response




@admin.register(RelatorioGerado)
class RelatorioGeradoAdmin(admin.ModelAdmin):
    list_display = ['avaliado', 'tipo_relatorio', 'data_geracao', 'download_link']
    list_filter = ['tipo_relatorio', 'data_geracao']
    search_fields = ['avaliado__nome']
    readonly_fields = ['data_geracao']
    
    def download_link(self, obj):
        if obj.arquivo_pdf:
            return format_html('<a href="{}" target="_blank">Download PDF</a>', obj.arquivo_pdf.url)
        return "N/A"
    download_link.short_description = "Download"


# Customização do admin site
admin.site.site_header = "Sistema de Avaliações Físicas"
admin.site.site_title = "Avaliações Físicas"
admin.site.index_title = "Painel de Administração"

