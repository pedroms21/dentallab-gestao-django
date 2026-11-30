from django.contrib import messages
from django.db import DatabaseError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro, vazio_para_none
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
    ficheiros = consultar(
        """SELECT f.id, f.nome, f.data_carregamento,
                  tf.designacao AS tipo_ficheiro, u.nome AS carregado_por_nome
           FROM ficheiro f
           JOIN tipo_ficheiro tf ON tf.id = f.tipo_ficheiro_id
           JOIN utilizador u ON u.id = f.carregado_por
           WHERE f.trabalho_id = %s AND f.eliminado_em IS NULL
           ORDER BY f.data_carregamento DESC""",
        [trabalho_id],
    )
    return render(request, "producao/detalhe.html", {
        "trabalho": trabalho[0],
        "etapas": etapas,
        "ficheiros": ficheiros,
    })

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


@require_POST
@so_para("Administrador")
def criar_tipo(request):
    eu = request.session["utilizador"]["id"]
    nome = request.POST.get("nome", "").strip()
    descricao = vazio_para_none(request.POST.get("descricao"))

    if not nome:
        messages.error(request, "O nome do tipo de trabalho é obrigatório.")
        return redirect("producao:tipos")

    try:
        executar(
            "INSERT INTO tipo_trabalho (nome, descricao, ativo) VALUES (%s, %s, TRUE)",
            [nome, descricao],
            eu,
        )
        messages.success(request, f"Tipo de trabalho «{nome}» criado.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:tipos")
@so_para("Administrador")
def etapas(request):
    lista_etapas = consultar(
        "SELECT id, nome, descricao, ativa FROM etapa ORDER BY ativa DESC, nome"
    )
    etapas_ativas = [e for e in lista_etapas if e["ativa"]]
    fluxos = consultar(
        """
        SELECT tt.id, tt.nome, tt.descricao, tt.ativo,
               COALESCE(
                   ARRAY_AGG(e.nome ORDER BY ett.ordem) FILTER (WHERE e.nome IS NOT NULL),
                   ARRAY[]::text[]
               ) AS etapas_nomes,
               COALESCE(
                   ARRAY_AGG(ett.etapa_id ORDER BY ett.ordem) FILTER (WHERE ett.etapa_id IS NOT NULL),
                   ARRAY[]::bigint[]
               ) AS etapas_ids
        FROM tipo_trabalho tt
        LEFT JOIN etapa_tipo_trabalho ett ON ett.tipo_trabalho_id = tt.id
        LEFT JOIN etapa e ON e.id = ett.etapa_id
        GROUP BY tt.id, tt.nome, tt.descricao, tt.ativo
        ORDER BY tt.nome
        """
    )
    return render(request, "producao/etapas.html", {
        "etapas": lista_etapas,
        "etapas_ativas": etapas_ativas,
        "fluxos": fluxos,
    })


@require_POST
@so_para("Administrador")
def criar_etapa(request):
    eu = request.session["utilizador"]["id"]
    nome = request.POST.get("nome", "").strip()
    descricao = vazio_para_none(request.POST.get("descricao"))
    if not nome:
        messages.error(request, "O nome da etapa é obrigatório.")
        return redirect("producao:etapas")
    try:
        executar(
            "INSERT INTO etapa (nome, descricao, ativa) VALUES (%s, %s, TRUE)",
            [nome, descricao],
            eu,
        )
        messages.success(request, f"Etapa «{nome}» criada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:etapas")


@require_POST
@so_para("Administrador")
def editar_etapa(request, etapa_id):
    eu = request.session["utilizador"]["id"]
    nome = request.POST.get("nome", "").strip()
    descricao = vazio_para_none(request.POST.get("descricao"))
    ativa = request.POST.get("ativa") == "on"
    if not nome:
        messages.error(request, "O nome da etapa é obrigatório.")
        return redirect("producao:etapas")
    try:
        executar(
            "UPDATE etapa SET nome = %s, descricao = %s, ativa = %s WHERE id = %s",
            [nome, descricao, ativa, etapa_id],
            eu,
        )
        messages.success(request, "Etapa atualizada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:etapas")


@require_POST
@so_para("Administrador")
def apagar_etapa(request, etapa_id):
    eu = request.session["utilizador"]["id"]
    try:
        executar("DELETE FROM etapa WHERE id = %s", [etapa_id], eu)
        messages.success(request, "Etapa apagada.")
    except DatabaseError as erro:
        messages.error(
            request,
            "Não foi possível apagar a etapa (pode estar associada a um fluxo ou trabalho): "
            + mensagem_de_erro(erro),
        )
    return redirect("producao:etapas")


@require_POST
@so_para("Administrador")
def guardar_fluxo(request):
    eu = request.session["utilizador"]["id"]
    tipo_id = request.POST.get("tipo_trabalho_id", "").strip()
    novo_nome = request.POST.get("novo_tipo_nome", "").strip()
    nova_descricao = vazio_para_none(request.POST.get("novo_tipo_descricao"))
    etapas_ids = [eid for eid in request.POST.getlist("etapa_id") if eid.strip()]

    if not etapas_ids:
        messages.error(request, "Adicione pelo menos uma etapa ao fluxo.")
        return redirect("producao:etapas")

    try:
        with transaction.atomic():
            if tipo_id == "__novo__":
                if not novo_nome:
                    messages.error(request, "Indique o nome do novo tipo de trabalho.")
                    return redirect("producao:etapas")
                tipo_id = executar(
                    "INSERT INTO tipo_trabalho (nome, descricao, ativo) VALUES (%s, %s, TRUE) RETURNING id",
                    [novo_nome, nova_descricao],
                    eu,
                )
            else:
                tipo_id = int(tipo_id)
                executar("DELETE FROM etapa_tipo_trabalho WHERE tipo_trabalho_id = %s", [tipo_id], eu)

            for ordem, etapa_id in enumerate(etapas_ids, start=1):
                executar(
                    "INSERT INTO etapa_tipo_trabalho (tipo_trabalho_id, ordem, etapa_id) VALUES (%s, %s, %s)",
                    [tipo_id, ordem, int(etapa_id)],
                    eu,
                )
        messages.success(request, "Fluxo de etapas guardado.")
    except ValueError:
        messages.error(request, "Dados inválidos no fluxo de etapas.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:etapas")


@require_POST
@so_para("Administrador")
def apagar_fluxo(request, tipo_id):
    eu = request.session["utilizador"]["id"]
    try:
        executar("DELETE FROM etapa_tipo_trabalho WHERE tipo_trabalho_id = %s", [tipo_id], eu)
        messages.success(request, "Fluxo de etapas apagado.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("producao:etapas")