from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro
from labcd.sessao import LABORATORIO, so_para

from .models import EtapaTipoTrabalho, EtapaTrabalho, TipoTrabalho


@so_para(*LABORATORIO)
def lista(request):
    """Trabalhos e a etapa em que estão (vista vw_trabalho)."""
    trabalhos = consultar("SELECT * FROM vw_trabalho ORDER BY id DESC")
    return render(request, "producao/lista.html", {"trabalhos": trabalhos})


@so_para(*LABORATORIO)
def detalhe(request, trabalho_id):
    """Etapas de um trabalho (vista vw_etapa_trabalho), com os botões iniciar/concluir."""
    trabalho = consultar("SELECT * FROM vw_trabalho WHERE id = %s", [trabalho_id])
    if not trabalho:
        messages.error(request, "Trabalho não encontrado.")
        return redirect("producao:lista")
    etapas = consultar("SELECT * FROM vw_etapa_trabalho WHERE trabalho_id = %s ORDER BY ordem", [trabalho_id])
    return render(request, "producao/detalhe.html", {"trabalho": trabalho[0], "etapas": etapas})


@require_POST
@so_para(*LABORATORIO)
def iniciar_etapa(request, etapa_id):
    """Procedimento pr_iniciar_etapa (o trigger T6 obriga a seguir a ordem das etapas)."""
    eu = request.session["utilizador"]["id"]
    trabalho_id = EtapaTrabalho.objects.get(id=etapa_id).trabalho_id
    try:
        executar("CALL pr_iniciar_etapa(%s, %s)", [etapa_id, eu], eu)
        messages.success(request, "Etapa iniciada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:detalhe", trabalho_id=trabalho_id)


@require_POST
@so_para(*LABORATORIO)
def concluir_etapa(request, etapa_id):
    """Procedimento pr_concluir_etapa (na última etapa, o trigger T7 conclui a ordem)."""
    eu = request.session["utilizador"]["id"]
    trabalho_id = EtapaTrabalho.objects.get(id=etapa_id).trabalho_id
    try:
        executar("CALL pr_concluir_etapa(%s, %s)", [etapa_id, eu], eu)
        messages.success(request, "Etapa concluída.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:detalhe", trabalho_id=trabalho_id)


@so_para(*LABORATORIO)
def tipos(request):
    """Tipos de trabalho e as suas etapas, lidos com os models (ORM do Django)."""
    lista_tipos = []
    for tipo in TipoTrabalho.objects.order_by("nome"):
        etapas = (EtapaTipoTrabalho.objects
                  .filter(tipo_trabalho=tipo)
                  .select_related("etapa")
                  .order_by("ordem"))
        lista_tipos.append({"tipo": tipo, "etapas": [e.etapa.nome for e in etapas]})
    return render(request, "producao/tipos.html", {"tipos": lista_tipos})
