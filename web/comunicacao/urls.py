from django.urls import path

from . import views

app_name = "comunicacao"

urlpatterns = [
    path("notificacoes/", views.notificacoes, name="notificacoes"),
    path("notificacoes/marcar-lidas/", views.marcar_lidas, name="marcar_lidas"),
    path("auditoria/", views.auditoria, name="auditoria"),
]
