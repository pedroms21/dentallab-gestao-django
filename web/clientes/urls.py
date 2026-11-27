from django.urls import path

from . import views

app_name = "clientes"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("<int:cliente_id>/desativar/", views.desativar, name="desativar"),
    path("alteracoes/<int:pedido_id>/decidir/", views.decidir_alteracao, name="decidir_alteracao"),
]
