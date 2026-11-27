import json

from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar
from labcd.sessao import login_obrigatorio, so_para


@login_obrigatorio
def notificacoes(request):
    utilizador_id = request.session["utilizador"]["id"]
    lista = consultar(
        """
        SELECT id, utilizador_id, ordem_trabalho_id, trabalho_id,
               mensagem, data_criacao, data_leitura
        FROM notificacao
        WHERE utilizador_id = %s
        ORDER BY data_criacao DESC
        LIMIT 50
        """,
        [utilizador_id],
    )
    return render(request, "comunicacao/notificacoes.html", {"notificacoes": lista})


@require_POST
@login_obrigatorio
def marcar_lidas(request):
    eu = request.session["utilizador"]["id"]
    executar("CALL pr_marcar_notificacoes_lidas(%s)", [eu], eu)
    messages.success(request, "Notificações marcadas como lidas.")
    return redirect("comunicacao:notificacoes")


def _como_dicionario(valor):
    if valor is None:
        return {}
    if isinstance(valor, dict):
        return valor
    if isinstance(valor, str):
        try:
            convertido = json.loads(valor)
        except json.JSONDecodeError:
            return {}
        return convertido if isinstance(convertido, dict) else {}
    return {}


def _valor_legivel(valor):
    if valor is None:
        return "Vazio"
    if isinstance(valor, str) and "T" in valor and valor.endswith("+00:00"):
        return valor.replace("T", " ").replace("+00:00", "")
    return str(valor)


def _nome_campo(campo):
    nomes = {
        "id": "Identificador",
        "nome": "Nome",
        "ordem": "Ordem",
        "ordem_id": "Ordem",
        "ordem_trabalho_id": "Ordem",
        "trabalho_id": "Trabalho",
        "etapa_id": "Etapa",
        "estado_ordem_id": "Estado da ordem",
        "aceite_por": "Aceite por",
        "prazo_entrega": "Prazo de entrega",
        "data_aceitacao": "Data de aceitação",
        "data_criacao": "Data de criação",
        "data_edicao": "Data de edição",
        "data_conclusao": "Data de conclusão",
        "utilizador_id": "Utilizador",
        "cliente_id": "Clínica",
        "tipo_trabalho_id": "Tipo de trabalho",
        "quantidade": "Quantidade",
        "preco": "Preço",
        "observacoes": "Observações",
        "ativo": "Ativo",
        "estado": "Estado",
    }
    return nomes.get(campo, campo.replace("_id", "").replace("_", " ").capitalize())


def _nome_tabela(tabela):
    nomes = {
        "ordem_trabalho": "Ordem de trabalho",
        "etapa_trabalho": "Etapa do trabalho",
        "trabalho": "Trabalho",
        "cliente": "Clínica",
        "utilizador": "Utilizador",
        "tipo_trabalho": "Tipo de trabalho",
        "ficheiro": "Ficheiro",
        "comentario": "Comentário",
        "notificacao": "Notificação",
    }
    return nomes.get(tabela, tabela.replace("_", " ").capitalize())


def _nome_acao(acao):
    nomes = {
        "INSERT": "Criado",
        "UPDATE": "Alterado",
        "DELETE": "Removido",
    }
    return nomes.get(acao, acao.capitalize())


def _o_que_mudou(registo):
    antes = _como_dicionario(registo["valores_anteriores"])
    depois = _como_dicionario(registo["valores_posteriores"])

    if registo["acao"] == "UPDATE":
        return [
            f"{_nome_campo(campo)}: {_valor_legivel(antes.get(campo))} → {_valor_legivel(valor)}"
            for campo, valor in depois.items()
            if antes.get(campo) != valor
        ]

    linha = depois or antes
    return [
        f"{_nome_campo(campo)}: {_valor_legivel(valor)}"
        for campo, valor in linha.items()
        if valor is not None
    ]


@so_para("Administrador")
def auditoria(request):
    registos = consultar(
        """
        SELECT r.id, r.utilizador_id, u.nome AS utilizador_nome,
               r.acao, r.entidade_afetada, r.id_entidade_afetada,
               r.data_hora, r.valores_anteriores, r.valores_posteriores
        FROM registo_auditoria AS r
        LEFT JOIN utilizador AS u ON u.id = r.utilizador_id
        ORDER BY r.id DESC
        LIMIT 100
        """
    )

    for registo in registos:
        registo["alteracoes"] = _o_que_mudou(registo)
        registo["acao_legivel"] = _nome_acao(registo["acao"])
        registo["tabela_legivel"] = _nome_tabela(registo["entidade_afetada"])

    return render(request, "comunicacao/auditoria.html", {"registos": registos})