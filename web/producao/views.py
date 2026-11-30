from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro
from labcd.sessao import LABORATORIO, so_para


@so_para(*LABORATORIO)
def lista(request):
    trabalhos = consultar("SELECT * FROM vw_trabalho ORDER BY id DESC")
    return render(request, "producao/lista.html", {"trabalhos": trabalhos})


@so_para(*LABORATORIO)
def detalhe(request, trabalho_id):
    trabalho = consultar("SELECT * FROM vw_trabalho WHERE id = %s", [trabalho_id])
    if not trabalho:
        messages.error(request, "Trabalho não encontrado.")
        return redirect("producao:lista")
    etapas = consultar("SELECT * FROM vw_etapa_trabalho WHERE trabalho_id = %s ORDER BY ordem", [trabalho_id])
    return render(request, "producao/detalhe.html", {"trabalho": trabalho[0], "etapas": etapas})


@require_POST
@so_para(*LABORATORIO)
def iniciar_etapa(request, etapa_id):
    eu = request.session["utilizador"]["id"]
    linhas = consultar("SELECT trabalho_id FROM etapa_trabalho WHERE id = %s", [etapa_id])
    if not linhas:
        messages.error(request, "Etapa não encontrada.")
        return redirect("producao:lista")
    trabalho_id = linhas[0]["trabalho_id"]
    try:
        executar("CALL pr_iniciar_etapa(%s, %s)", [etapa_id, eu], eu)
        messages.success(request, "Etapa iniciada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:detalhe", trabalho_id=trabalho_id)


@require_POST
@so_para(*LABORATORIO)
def concluir_etapa(request, etapa_id):
    eu = request.session["utilizador"]["id"]
    linhas = consultar("SELECT trabalho_id FROM etapa_trabalho WHERE id = %s", [etapa_id])
    if not linhas:
        messages.error(request, "Etapa não encontrada.")
        return redirect("producao:lista")
    trabalho_id = linhas[0]["trabalho_id"]
    try:
        executar("CALL pr_concluir_etapa(%s, %s)", [etapa_id, eu], eu)
        messages.success(request, "Etapa concluída.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:detalhe", trabalho_id=trabalho_id)


@so_para(*LABORATORIO)
def tipos(request):
    linhas = consultar(
        """
        SELECT tt.id, tt.nome, tt.descricao, tt.ativo,
               COALESCE(
                   ARRAY_AGG(e.nome ORDER BY ett.ordem) FILTER (WHERE e.nome IS NOT NULL),
                   ARRAY[]::text[]
               ) AS etapas
        FROM tipo_trabalho tt
        LEFT JOIN etapa_tipo_trabalho ett ON ett.tipo_trabalho_id = tt.id
        LEFT JOIN etapa e ON e.id = ett.etapa_id
        GROUP BY tt.id, tt.nome, tt.descricao, tt.ativo
        ORDER BY tt.nome
        """
    )
    lista_tipos = [{"tipo": linha, "etapas": linha["etapas"]} for linha in linhas]
    return render(request, "producao/tipos.html", {"tipos": lista_tipos})