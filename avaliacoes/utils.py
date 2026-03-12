import re
import json
import base64
from io import BytesIO
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
from django.conf import settings
import os

def processar_pdf_avaliacao(pdf_path):
    """
    Processa um PDF de avaliação e extrai os dados
    Retorna um dicionário com os dados extraídos ou None se falhar
    """
    try:
        # Aqui você implementaria a lógica de extração do PDF
        # Por enquanto, retornamos dados simulados para teste
        # Em produção, você usaria bibliotecas como PyPDF2, pdfplumber, etc.
        
        dados = {
            'data_avaliacao': datetime.now().date(),
            'peso': 85.5,
            'imc': 26.8,
            'gordura_percent': 18.5,
            'massa_muscular': 55.2,
            'massa_gorda': 15.8,
            'massa_livre_gordura': 69.7,
            'soma_dobras': 95.2,
            'rcq': 0.89,
            'classificacao_gordura': 'Bom',
        }
        
        return dados
        
    except Exception as e:
        print(f"Erro ao processar PDF: {e}")
        return None

def gerar_graficos_avaliacao(avaliacoes):
    """
    Gera gráficos para as avaliações fornecidas
    Retorna um dicionário com os gráficos em base64
    """
    if not avaliacoes:
        return None
    
    # Converter QuerySet para lista de dicionários
    dados = []
    for avaliacao in avaliacoes:
        dados.append({
            'data': avaliacao.data_avaliacao,
            'peso': float(avaliacao.peso_atual),
            'imc': float(avaliacao.imc),
            'gordura_percent': float(avaliacao.percentual_gordura),
            'massa_muscular': float(avaliacao.massa_muscular),
        })
    
    df = pd.DataFrame(dados)
    df['data'] = pd.to_datetime(df['data'])
    
    graficos = {}
    
    # Configurar estilo dos gráficos
    plt.style.use('default')
    plt.rcParams['figure.figsize'] = (10, 6)
    plt.rcParams['font.size'] = 12
    
    # Gráfico de Peso
    fig, ax = plt.subplots()
    ax.plot(df['data'], df['peso'], marker='o', linewidth=2, markersize=8, color='#2E86AB')
    ax.set_title('Evolução do Peso', fontsize=16, fontweight='bold')
    ax.set_xlabel('Data da Avaliação')
    ax.set_ylabel('Peso (kg)')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    graficos['peso'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # Gráfico de IMC
    fig, ax = plt.subplots()
    ax.plot(df['data'], df['imc'], marker='o', linewidth=2, markersize=8, color='#A23B72')
    ax.set_title('Evolução do IMC', fontsize=16, fontweight='bold')
    ax.set_xlabel('Data da Avaliação')
    ax.set_ylabel('IMC')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    graficos['imc'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # Gráfico de Gordura Corporal
    fig, ax = plt.subplots()
    ax.plot(df['data'], df['gordura_percent'], marker='o', linewidth=2, markersize=8, color='#F18F01')
    ax.set_title('Evolução do Percentual de Gordura', fontsize=16, fontweight='bold')
    ax.set_xlabel('Data da Avaliação')
    ax.set_ylabel('Gordura (%)')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    graficos['gordura'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    # Gráfico de Massa Muscular
    fig, ax = plt.subplots()
    ax.plot(df['data'], df['massa_muscular'], marker='o', linewidth=2, markersize=8, color='#C73E1D')
    ax.set_title('Evolução da Massa Muscular', fontsize=16, fontweight='bold')
    ax.set_xlabel('Data da Avaliação')
    ax.set_ylabel('Massa Muscular (kg)')
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    graficos['massa_muscular'] = base64.b64encode(buffer.getvalue()).decode()
    plt.close()
    
    return graficos

def calcular_indicadores(avaliacoes):
    """
    Calcula indicadores e estatísticas das avaliações
    """
    if not avaliacoes or len(avaliacoes) < 2:
        return None
    
    primeira = avaliacoes.first()
    ultima = avaliacoes.last()
    
    indicadores = {
        'variacao_peso': float(ultima.peso_atual) - float(primeira.peso_atual),
        'variacao_imc': float(ultima.imc) - float(primeira.imc),
        'variacao_gordura': float(ultima.percentual_gordura) - float(primeira.percentual_gordura),
        'variacao_massa_muscular': float(ultima.massa_muscular) - float(primeira.massa_muscular),
        'periodo_dias': (ultima.data_avaliacao - primeira.data_avaliacao).days,
        'total_avaliacoes': len(avaliacoes),
        'peso_medio': sum(float(a.peso_atual) for a in avaliacoes) / len(avaliacoes),
        'imc_medio': sum(float(a.imc) for a in avaliacoes) / len(avaliacoes),
    }
    
    # Classificações de progresso
    indicadores['progresso_peso'] = 'positivo' if indicadores['variacao_peso'] < 0 else 'negativo' if indicadores['variacao_peso'] > 0 else 'neutro'
    indicadores['progresso_gordura'] = 'positivo' if indicadores['variacao_gordura'] < 0 else 'negativo' if indicadores['variacao_gordura'] > 0 else 'neutro'
    indicadores['progresso_massa_muscular'] = 'positivo' if indicadores['variacao_massa_muscular'] > 0 else 'negativo' if indicadores['variacao_massa_muscular'] < 0 else 'neutro'
    
    return indicadores

def gerar_relatorio_pdf(avaliado, avaliacoes):
    """
    Gera um relatório em PDF com todas as informações do avaliado
    """
    # Esta função seria implementada usando reportlab ou weasyprint
    # Por enquanto, retorna None
    return None

