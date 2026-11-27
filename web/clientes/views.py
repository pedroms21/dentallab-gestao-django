from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro, vazio_para_none
from labcd.sessao import so_para


@so_para("Administrador")
def lista(request):
    """Lista de clínicas (vista vw_cliente) e formulário para criar uma nova (fn_cliente_crud)."""
    eu = request.session["utilizador"]["id"]

    if request.method == "POST":
        try:
            executar(
                """SELECT fn_cliente_crud(p_operacao => 'CREATE', p_id => NULL,
                       p_nome => %s, p_nif => %s, p_morada_faturacao => %s,
                       p_email => %s, p_telefone => %s)""",
                [vazio_para_none(request.POST.get(campo))
                 for campo in ("nome", "nif", "morada_faturacao", "email", "telefone")],
                eu)
            messages.success(request, "Clínica criada.")
            return redirect("clientes:lista")
        except DatabaseError as erro:
            messages.error(request, mensagem_de_erro(erro))

    clientes = consultar("SELECT * FROM vw_cliente ORDER BY ativo DESC, nome")
    pedidos = consultar("SELECT * FROM vw_alteracao_cliente WHERE estado = 'pendente' ORDER BY data_pedido")
    return render(request, "clientes/lista.html", {"clientes": clientes, "pedidos": pedidos})


@require_POST
@so_para("Administrador")
def desativar(request, cliente_id):
    """Desativa a clínica e as contas de acesso dela (fn_cliente_crud com DELETE)."""
    eu = request.session["utilizador"]["id"]
    try:
        executar("SELECT fn_cliente_crud('DELETE', %s)", [cliente_id], eu)
        messages.success(request, "Clínica desativada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("clientes:lista")


@require_POST
@so_para("Administrador")
def decidir_alteracao(request, pedido_id):
    """Aprova ou rejeita um pedido de alteração de dados (fn_decidir_alteracao_cliente)."""
    eu = request.session["utilizador"]["id"]
    aprovar = request.POST.get("decisao") == "aprovar"
    try:
        executar("SELECT fn_decidir_alteracao_cliente(%s, %s, %s, %s)",
                 [pedido_id, eu, aprovar, vazio_para_none(request.POST.get("motivo"))], eu)
        messages.success(request, "Pedido aprovado." if aprovar else "Pedido rejeitado.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("clientes:lista")
