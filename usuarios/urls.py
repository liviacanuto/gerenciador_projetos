from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),

    path('usuarios/', views.gerenciar_usuarios_view, name='gerenciar_usuarios'),
    path('usuarios/adicionar/', views.adicionar_usuario_view, name='adicionar_usuario'),
    path('usuarios/editar/<int:usuario_id>/', views.editar_usuario_view, name='editar_usuario'),
    path('usuarios/excluir/<int:usuario_id>/', views.excluir_usuario_view, name='excluir_usuario'),
    
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('empresa/<int:empresa_id>/projetos/', views.projetos_view, name='projetos'),
    path('empresa/nova/', views.nova_empresa_view, name='nova_empresa'),
    path('empresa/editar/<int:empresa_id>/', views.editar_empresa_view, name='editar_empresa'),
    path('empresa/excluir/<int:empresa_id>/', views.excluir_empresa_view, name='excluir_empresa'),
    path('empresa/<int:empresa_id>/projeto/novo/', views.novo_projeto_view, name='novo_projeto'),
    path('empresa/<int:empresa_id>/membros/', views.gerenciar_membros_empresa_view, name='gerenciar_membros_empresa'),

    path('projeto/editar/<int:projeto_id>/', views.editar_projeto_view, name='editar_projeto'),
    path('projeto/excluir/<int:projeto_id>/', views.excluir_projeto_view, name='excluir_projeto'),
    path('projeto/<int:projeto_id>/membros/', views.gerenciar_membros_projeto_view, name='gerenciar_membros_projeto'),
]
