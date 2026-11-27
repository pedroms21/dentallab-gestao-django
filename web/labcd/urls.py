"""
Endereços do site. Cada app tem o seu ficheiro urls.py; aqui só se juntam.
"""
from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("contas/", include("contas.urls")),
    path("clientes/", include("clientes.urls")),
    path("ordens/", include("ordens.urls")),
    path("producao/", include("producao.urls")),
    path("comunicacao/", include("comunicacao.urls")),
]
