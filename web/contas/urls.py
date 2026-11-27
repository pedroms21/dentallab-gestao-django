from django.urls import path

from . import views

app_name = "contas"

urlpatterns = [
    path("entrar/", views.entrar, name="entrar"),
    path("sair/", views.sair, name="sair"),
    path("", views.lista, name="lista"),
    path("<int:utilizador_id>/aprovar/", views.aprovar, name="aprovar"),
    path("<int:utilizador_id>/desativar/", views.desativar, name="desativar"),
]
