"""
Quem tem o login feito.

Depois do login (contas/views.py), a sessão guarda um dicionário:
    request.session["utilizador"] = {"id": 1, "nome": "...", "cargo": "Administrador", "cliente_id": None}
"""
from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect

from comunicacao.models import Notificacao

LABORATORIO = ("Administrador", "Colaborador")


def so_para(*cargos):
    """
    Decorador para as views: obriga a ter login feito e, se forem indicados cargos,
    a ter um desses cargos. Exemplo:
        @so_para("Administrador")
        def lista(request): ...
    """
    def decorador(view):
        @wraps(view)
        def envolvida(request, *args, **kwargs):
            utilizador = request.session.get("utilizador")
            if not utilizador:
                return redirect("contas:entrar")
            if cargos and utilizador["cargo"] not in cargos:
                messages.error(request, "Não tem permissão para abrir essa página.")
                return redirect("inicio")
            return view(request, *args, **kwargs)
        return envolvida
    return decorador


# basta ter login feito, seja qual for o cargo
login_obrigatorio = so_para()


def utilizador_na_sessao(request):
    """Disponibiliza {{ utilizador }} e {{ por_ler }} em todos os templates (ver settings.py)."""
    utilizador = request.session.get("utilizador")
    por_ler = 0
    if utilizador:
        por_ler = Notificacao.objects.filter(utilizador_id=utilizador["id"], data_leitura__isnull=True).count()
    return {"utilizador": utilizador, "por_ler": por_ler}
