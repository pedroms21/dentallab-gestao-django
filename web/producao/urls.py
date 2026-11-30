from django.urls import path

from . import views

app_name = "producao"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("tipos/", views.tipos, name="tipos"),
    path("tipos/criar/", views.criar_tipo, name="criar_tipo"),
    path("etapas/", views.etapas, name="etapas"),
    path("etapas/criar/", views.criar_etapa, name="criar_etapa"),
    path("etapas/<int:etapa_id>/editar/", views.editar_etapa, name="editar_etapa"),
    path("etapas/<int:etapa_id>/apagar/", views.apagar_etapa, name="apagar_etapa"),
    path("fluxos/guardar/", views.guardar_fluxo, name="guardar_fluxo"),
    path("fluxos/<int:tipo_id>/apagar/", views.apagar_fluxo, name="apagar_fluxo"),
    path("<int:trabalho_id>/", views.detalhe, name="detalhe"),
    path("etapas/<int:etapa_id>/iniciar/", views.iniciar_etapa, name="iniciar_etapa"),
    path("etapas/<int:etapa_id>/concluir/", views.concluir_etapa, name="concluir_etapa"),
]