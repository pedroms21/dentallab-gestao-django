from django.contrib import messages
from django.db import DatabaseError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro, vazio_para_none
from labcd.sessao import LABORATORIO, login_obrigatorio, so_para


@login_obrigatorio
def lista(request):
    utilizador = request.session["utilizador"]
    if utilizador["cliente_id"]:
        encomendas = consultar(
            """SELECT v.*, COALESCE(t.total_trabalhos, 0) AS total_trabalhos
               FROM vw_ordem_trabalho v
               JOIN ordem_trabalho o ON o.id = v.id
               LEFT JOIN (
                   SELECT ordem_trabalho_id, count(*) AS total_trabalhos
                   FROM vw_trabalho
                   GROUP BY ordem_trabalho_id
               ) t ON t.ordem_trabalho_id = v.id
               WHERE o.cliente_id = %s
               ORDER BY v.id DESC""",
            [utilizador["cliente_id"]],
        )
    else:
        encomendas = consultar(
            """SELECT v.*, COALESCE(t.total_trabalhos, 0) AS total_trabalhos
               FROM vw_ordem_trabalho v
               LEFT JOIN (
                   SELECT ordem_trabalho_id, count(*) AS total_trabalhos
                   FROM vw_trabalho
                   GROUP BY ordem_trabalho_id
               ) t ON t.ordem_trabalho_id = v.id
               ORDER BY v.id DESC"""
        )
    return render(request, "ordens/lista.html", {
        "ordens": encomendas,
        "do_laboratorio": utilizador["cargo"] in LABORATORIO,
    })


def _texto_para_dentes(texto):
    dentes = [int(numero) for numero in texto.replace(",", " ").split()]
    if not dentes:
        raise ValueError
    return dentes


@so_para("Cliente")
def nova(request):
    utilizador = request.session["utilizador"]

    if request.method == "POST":
        dados = request.POST
        tipos_sel = dados.getlist("tipo_trabalho")
        naturezas = dados.getlist("natureza")
        cores = dados.getlist("cor")
        dentes_lista = dados.getlist("dentes")

        try:
            if not tipos_sel:
                raise ValueError
            idade = int(dados["idade"]) if dados.get("idade") else None
            trabalhos_novos = []
            for tipo_id, natureza, cor, dentes_txt in zip(tipos_sel, naturezas, cores, dentes_lista):
                trabalhos_novos.append((
                    tipo_id,
                    natureza,
                    vazio_para_none(cor),
                    _texto_para_dentes(dentes_txt),
                ))

            with transaction.atomic():
                ordem_id = executar(
                    """SELECT fn_ordem_trabalho_crud(p_operacao => 'CREATE', p_id => NULL,
                           p_cliente_id => %s, p_criado_por => %s,
                           p_nome_medico_responsavel => %s, p_nome_paciente => %s,
                           p_sexo_paciente => %s, p_idade_paciente => %s::smallint,
                           p_observacoes => %s)""",
                    [
                        utilizador["cliente_id"],
                        utilizador["id"],
                        vazio_para_none(dados.get("medico")),
                        vazio_para_none(dados.get("paciente")),
                        vazio_para_none(dados.get("sexo")),
                        idade,
                        vazio_para_none(dados.get("observacoes")),
                    ],
                    utilizador["id"],
                )
                for tipo_id, natureza, cor, dentes in trabalhos_novos:
                    executar(
                        "SELECT fn_trabalho_crud('CREATE', NULL, %s, %s, %s, %s, %s::smallint[])",
                        [ordem_id, tipo_id, natureza, cor, dentes],
                        utilizador["id"],
                    )
            messages.success(
                request,
                f"Encomenda n.º {ordem_id} enviada para validação com {len(trabalhos_novos)} trabalho(s).",
            )
            return redirect("ordens:detalhe", ordem_id=ordem_id)
        except ValueError:
            messages.error(request, "Verifique os dados: a idade e os dentes têm de ser números válidos.")
        except DatabaseError as erro:
            messages.error(request, mensagem_de_erro(erro))

    tipos = consultar("SELECT id, nome FROM tipo_trabalho WHERE ativo = TRUE ORDER BY nome")
    return render(request, "ordens/nova.html", {"tipos": tipos})


@login_obrigatorio
def detalhe(request, ordem_id):
    utilizador = request.session["utilizador"]

    if utilizador["cliente_id"] and not consultar(
        "SELECT 1 FROM ordem_trabalho WHERE id = %s AND cliente_id = %s",
        [ordem_id, utilizador["cliente_id"]],
    ):
        messages.error(request, "Encomenda não encontrada.")
        return redirect("ordens:lista")

    linhas = consultar("SELECT * FROM vw_ordem_trabalho WHERE id = %s", [ordem_id])
    if not linhas:
        messages.error(request, "Encomenda não encontrada.")
        return redirect("ordens:lista")

    return render(request, "ordens/detalhe.html", {
        "ordem": linhas[0],
        "trabalhos": consultar("SELECT * FROM vw_trabalho WHERE ordem_trabalho_id = %s ORDER BY id", [ordem_id]),
        "estados": consultar("SELECT id, designacao FROM estado_ordem ORDER BY id"),
        "do_laboratorio": utilizador["cargo"] in LABORATORIO,
    })


@require_POST
@so_para(*LABORATORIO)
def aceitar(request, ordem_id):
    eu = request.session["utilizador"]["id"]
    try:
        executar("CALL pr_aceitar_ordem(%s, %s, %s)", [ordem_id, eu, vazio_para_none(request.POST.get("prazo"))], eu)
        messages.success(request, f"Encomenda n.º {ordem_id} aceite.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    if request.POST.get("origem") == "lista":
        return redirect("ordens:lista")
    return redirect("ordens:detalhe", ordem_id=ordem_id)


@require_POST
@so_para(*LABORATORIO)
def mudar_estado(request, ordem_id):
    eu = request.session["utilizador"]["id"]
    novo_estado = request.POST.get("estado")
    try:
        executar(
            "CALL pr_mudar_estado_ordem(%s, %s, %s, %s)",
            [ordem_id, eu, novo_estado, vazio_para_none(request.POST.get("motivo"))],
            eu,
        )
        if novo_estado == "Rejeitado":
            messages.success(request, f"Encomenda n.º {ordem_id} rejeitada.")
        else:
            messages.success(request, "Estado da encomenda alterado.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    if request.POST.get("origem") == "lista":
        return redirect("ordens:lista")
    return redirect("ordens:detalhe", ordem_id=ordem_id)