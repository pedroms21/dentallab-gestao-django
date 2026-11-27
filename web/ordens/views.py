from django.contrib import messages
from django.db import DatabaseError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro, vazio_para_none
from labcd.sessao import LABORATORIO, login_obrigatorio, so_para
from producao.models import TipoTrabalho

from .models import EstadoOrdem, OrdemTrabalho


@login_obrigatorio
def lista(request):
    """Ordens de trabalho (vista vw_ordem_trabalho). A clínica só vê as suas."""
    utilizador = request.session["utilizador"]
    if utilizador["cliente_id"]:
        ordens = consultar(
            """SELECT v.* FROM vw_ordem_trabalho v JOIN ordem_trabalho o ON o.id = v.id
               WHERE o.cliente_id = %s ORDER BY v.id DESC""",
            [utilizador["cliente_id"]])
    else:
        ordens = consultar("SELECT * FROM vw_ordem_trabalho ORDER BY id DESC")
    return render(request, "ordens/lista.html", {"ordens": ordens})


def _texto_para_dentes(texto):
    """'11, 21 22' -> [11, 21, 22]. Os números são validados pela BD (numeração FDI)."""
    return [int(numero) for numero in texto.replace(",", " ").split()]


@so_para("Cliente")
def nova(request):
    """
    A clínica faz uma ordem com um trabalho. São duas funções da BD
    (fn_ordem_trabalho_crud e fn_trabalho_crud) dentro da mesma transação:
    se a segunda falhar, a ordem também não fica criada.
    """
    utilizador = request.session["utilizador"]

    if request.method == "POST":
        dados = request.POST
        try:
            dentes = _texto_para_dentes(dados.get("dentes", ""))
            idade = int(dados["idade"]) if dados.get("idade") else None
            with transaction.atomic():
                ordem_id = executar(
                    """SELECT fn_ordem_trabalho_crud(p_operacao => 'CREATE', p_id => NULL,
                           p_cliente_id => %s, p_criado_por => %s,
                           p_nome_medico_responsavel => %s, p_nome_paciente => %s,
                           p_sexo_paciente => %s, p_idade_paciente => %s::smallint,
                           p_observacoes => %s)""",
                    [utilizador["cliente_id"], utilizador["id"],
                     vazio_para_none(dados.get("medico")), vazio_para_none(dados.get("paciente")),
                     vazio_para_none(dados.get("sexo")), idade, vazio_para_none(dados.get("observacoes"))],
                    utilizador["id"])
                executar(
                    "SELECT fn_trabalho_crud('CREATE', NULL, %s, %s, %s, %s, %s::smallint[])",
                    [ordem_id, dados.get("tipo_trabalho"), dados.get("natureza"),
                     vazio_para_none(dados.get("cor")), dentes],
                    utilizador["id"])
            messages.success(request, f"Ordem n.º {ordem_id} enviada para avaliação.")
            return redirect("ordens:detalhe", ordem_id=ordem_id)
        except ValueError:
            messages.error(request, "A idade e os dentes têm de ser números.")
        except DatabaseError as erro:
            messages.error(request, mensagem_de_erro(erro))

    tipos = TipoTrabalho.objects.filter(ativo=True).order_by("nome")
    return render(request, "ordens/nova.html", {"tipos": tipos})


@login_obrigatorio
def detalhe(request, ordem_id):
    utilizador = request.session["utilizador"]

    # a clínica só pode abrir as suas ordens (consulta com o model OrdemTrabalho)
    if utilizador["cliente_id"] and not OrdemTrabalho.objects.filter(
            id=ordem_id, cliente_id=utilizador["cliente_id"]).exists():
        messages.error(request, "Ordem não encontrada.")
        return redirect("ordens:lista")

    linhas = consultar("SELECT * FROM vw_ordem_trabalho WHERE id = %s", [ordem_id])
    if not linhas:
        messages.error(request, "Ordem não encontrada.")
        return redirect("ordens:lista")

    return render(request, "ordens/detalhe.html", {
        "ordem": linhas[0],
        "trabalhos": consultar("SELECT * FROM vw_trabalho WHERE ordem_trabalho_id = %s ORDER BY id", [ordem_id]),
        "estados": EstadoOrdem.objects.order_by("id"),
        "do_laboratorio": utilizador["cargo"] in LABORATORIO,
    })


@require_POST
@so_para(*LABORATORIO)
def aceitar(request, ordem_id):
    """Procedimento pr_aceitar_ordem (o trigger T3 avisa a clínica)."""
    eu = request.session["utilizador"]["id"]
    try:
        executar("CALL pr_aceitar_ordem(%s, %s, %s)", [ordem_id, eu, vazio_para_none(request.POST.get("prazo"))], eu)
        messages.success(request, "Ordem aceite.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("ordens:detalhe", ordem_id=ordem_id)


@require_POST
@so_para(*LABORATORIO)
def mudar_estado(request, ordem_id):
    """Procedimento pr_mudar_estado_ordem (os triggers T2 e T3 tratam das datas e do aviso)."""
    eu = request.session["utilizador"]["id"]
    try:
        executar("CALL pr_mudar_estado_ordem(%s, %s, %s, %s)",
                 [ordem_id, eu, request.POST.get("estado"), vazio_para_none(request.POST.get("motivo"))], eu)
        messages.success(request, "Estado alterado.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("ordens:detalhe", ordem_id=ordem_id)
