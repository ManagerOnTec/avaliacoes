from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('avaliado/<int:avaliado_id>/', views.avaliado_detail, name='avaliado_detail'),
    path('avaliacao/<int:avaliacao_id>/', views.avaliacao_detail, name='avaliacao_detail'),
    path('upload/', views.upload_pdf, name='upload_pdf'),
    path('comparar/', views.comparar_avaliacoes, name='comparar_avaliacoes'),
    path('api/avaliacoes/<int:avaliado_id>/', views.api_avaliacoes_avaliado, name='api_avaliacoes_avaliado'),
]

