from django.urls import path

from . import views

app_name = "ordens"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("nova/", views.nova, name="nova"),
    path("<int:ordem_id>/", views.detalhe, name="detalhe"),
    path("<int:ordem_id>/aceitar/", views.aceitar, name="aceitar"),
    path("<int:ordem_id>/estado/", views.mudar_estado, name="mudar_estado"),
    path("<int:ordem_id>/ficheiros/<int:ficheiro_id>/", views.descarregar_ficheiro, name="descarregar_ficheiro"),
]