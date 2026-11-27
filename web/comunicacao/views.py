from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import executar
from labcd.sessao import login_obrigatorio, so_para

from .models import Notificacao, RegistoAuditoria


@login_obrigatorio
def notificacoes(request):
    """Notificações do utilizador (criadas pelos triggers T3 e T4), lidas com o model Notificacao."""
    lista = (Notificacao.objects
             .filter(utilizador_id=request.session["utilizador"]["id"])
             .order_by("-data_criacao")[:50])
    return render(request, "comunicacao/notificacoes.html", {"notificacoes": lista})


@require_POST
@login_obrigatorio
def marcar_lidas(request):
    """Procedimento pr_marcar_notificacoes_lidas."""
    eu = request.session["utilizador"]["id"]
    executar("CALL pr_marcar_notificacoes_lidas(%s)", [eu], eu)
    messages.success(request, "Notificações marcadas como lidas.")
    return redirect("comunicacao:notificacoes")


def _o_que_mudou(registo):
    """
    Resume um registo de auditoria numa lista de textos curtos:
      * UPDATE: só os campos que mudaram ("estado_ordem_id: 3 → 4");
      * INSERT / DELETE: os campos preenchidos da linha criada / apagada.
    """
    antes = registo.valores_anteriores or {}
    depois = registo.valores_posteriores or {}
    if registo.acao == "UPDATE":
        return [f"{campo}: {antes.get(campo)} → {valor}"
                for campo, valor in depois.items() if antes.get(campo) != valor]
    linha = depois or antes
    return [f"{campo}: {valor}" for campo, valor in linha.items() if valor is not None]


@so_para("Administrador")
def auditoria(request):
    """Últimos 100 registos de auditoria (escritos pelo trigger T1)."""
    registos = RegistoAuditoria.objects.select_related("utilizador").order_by("-id")[:100]
    for registo in registos:
        registo.alteracoes = _o_que_mudou(registo)
    return render(request, "comunicacao/auditoria.html", {"registos": registos})
