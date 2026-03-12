from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.conf import settings
import json
import os
import re
from .models import Avaliado, Avaliacao
from .utils import processar_pdf_avaliacao, gerar_graficos_avaliacao, calcular_indicadores

def dashboard(request):
    """Dashboard principal com lista de avaliados e suas avaliações"""
    avaliados = Avaliado.objects.all()
    context = {
        'avaliados': avaliados,
        'total_avaliados': avaliados.count(),
        'total_avaliacoes': Avaliacao.objects.count(),
    }
    return render(request, 'avaliacoes/dashboard.html', context)

def avaliado_detail(request, avaliado_id):
    """Detalhes de um avaliado específico com todas suas avaliações"""
    avaliado = get_object_or_404(Avaliado, id=avaliado_id)
    avaliacoes = avaliado.avaliacoes.all().order_by('data_avaliacao')
    
    # Gerar gráficos se houver mais de uma avaliação
    graficos_data = None
    indicadores = None
    
    if avaliacoes.count() > 1:
        graficos_data = gerar_graficos_avaliacao(avaliacoes)
        indicadores = calcular_indicadores(avaliacoes)
    
    context = {
        'avaliado': avaliado,
        'avaliacoes': avaliacoes,
        'graficos_data': graficos_data,
        'indicadores': indicadores,
    }
    return render(request, 'avaliacoes/avaliado_detail.html', context)

def avaliacao_detail(request, avaliacao_id):
    """Detalhes de uma avaliação específica"""
    avaliacao = get_object_or_404(Avaliacao, id=avaliacao_id)
    context = {
        'avaliacao': avaliacao,
        'avaliado': avaliacao.avaliado,
    }
    return render(request, 'avaliacoes/avaliacao_detail.html', context)

@csrf_exempt
def upload_pdf(request):
    """Upload e processamento de PDF de avaliação"""
    if request.method == 'POST':
        try:
            avaliado_id = request.POST.get('avaliado_id')
            pdf_file = request.FILES.get('pdf_file')
            
            if not avaliado_id or not pdf_file:
                return JsonResponse({'error': 'Avaliado e arquivo PDF são obrigatórios'}, status=400)
            
            avaliado = get_object_or_404(Avaliado, id=avaliado_id)
            
            # Salvar arquivo temporariamente
            file_path = default_storage.save(f'temp/{pdf_file.name}', pdf_file)
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            # Processar PDF
            dados_avaliacao = processar_pdf_avaliacao(full_path)
            
            if dados_avaliacao:
                # Criar nova avaliação
                avaliacao = Avaliacao.objects.create(
                    avaliado=avaliado,
                    **dados_avaliacao
                )
                
                # Remover arquivo temporário
                default_storage.delete(file_path)
                
                return JsonResponse({
                    'success': True,
                    'message': 'Avaliação processada com sucesso!',
                    'avaliacao_id': avaliacao.id
                })
            else:
                # Remover arquivo temporário
                default_storage.delete(file_path)
                return JsonResponse({'error': 'Não foi possível processar o PDF'}, status=400)
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    # GET request - mostrar formulário
    avaliados = Avaliado.objects.all()
    return render(request, 'avaliacoes/upload_pdf.html', {'avaliados': avaliados})

def comparar_avaliacoes(request):
    """Página de comparação entre avaliações"""
    avaliados = Avaliado.objects.all()
    
    if request.method == 'POST':
        avaliacao_ids = request.POST.getlist('avaliacoes')
        if len(avaliacao_ids) < 2:
            messages.error(request, 'Selecione pelo menos 2 avaliações para comparar')
            return redirect('comparar_avaliacoes')
        
        avaliacoes = Avaliacao.objects.filter(id__in=avaliacao_ids).order_by('data_avaliacao')
        graficos_data = gerar_graficos_avaliacao(avaliacoes)
        indicadores = calcular_indicadores(avaliacoes)
        
        context = {
            'avaliacoes': avaliacoes,
            'graficos_data': graficos_data,
            'indicadores': indicadores,
            'avaliados': avaliados,
        }
        return render(request, 'avaliacoes/comparacao.html', context)
    
    context = {'avaliados': avaliados}
        
    return render(request, 'avaliacoes/comparar_form.html', context)

def api_avaliacoes_avaliado(request, avaliado_id):
    """API para obter avaliações de um avaliado específico"""
    avaliado = get_object_or_404(Avaliado, id=avaliado_id)
    avaliacoes = avaliado.avaliacoes.all().order_by('data_avaliacao')
    
    data = []
    for avaliacao in avaliacoes:
        data.append({
            'id': avaliacao.id,
            'data_avaliacao': avaliacao.data_avaliacao.strftime('%d/%m/%Y'),
            'peso': float(avaliacao.peso_atual),
            'imc': float(avaliacao.imc),
            'gordura_percent': float(avaliacao.percentual_gordura),
            'massa_muscular': float(avaliacao.massa_muscular),
        })
    
    return JsonResponse({'avaliacoes': data})

