from django.shortcuts import render

from .bd import consultar
from .sessao import login_obrigatorio


@login_obrigatorio
def inicio(request):
    """Página inicial: número de ordens em cada estado (lidas da vista vw_ordem_trabalho)."""
    utilizador = request.session["utilizador"]

    if utilizador["cliente_id"]:
        # a clínica só conta as suas ordens
        resumo = consultar(
            """SELECT v.estado, count(*) AS total
               FROM vw_ordem_trabalho v JOIN ordem_trabalho o ON o.id = v.id
               WHERE o.cliente_id = %s
               GROUP BY v.estado ORDER BY v.estado""",
            [utilizador["cliente_id"]])
    else:
        resumo = consultar(
            "SELECT estado, count(*) AS total FROM vw_ordem_trabalho GROUP BY estado ORDER BY estado")

    return render(request, "inicio.html", {"resumo": resumo})
