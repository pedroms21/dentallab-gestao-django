from django.urls import path

from . import views

app_name = "producao"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("tipos/", views.tipos, name="tipos"),
    path("<int:trabalho_id>/", views.detalhe, name="detalhe"),
    path("etapas/<int:etapa_id>/iniciar/", views.iniciar_etapa, name="iniciar_etapa"),
    path("etapas/<int:etapa_id>/concluir/", views.concluir_etapa, name="concluir_etapa"),
]
