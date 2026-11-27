import bcrypt
from django.contrib import messages
from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro
from labcd.sessao import so_para


def entrar(request):
    """Login: a função fn_utilizador_login devolve o hash; o bcrypt compara com a password."""
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        linhas = consultar("SELECT * FROM fn_utilizador_login(%s)", [email])
        conta = linhas[0] if linhas else None

        if conta is None or not bcrypt.checkpw(password.encode(), conta["password_hash"].encode()):
            messages.error(request, "Email ou password errados.")
        elif not conta["ativo"]:
            messages.error(request, "Esta conta está desativada.")
        elif not conta["aprovado"]:
            messages.error(request, "Esta conta ainda está à espera de aprovação.")
        else:
            request.session["utilizador"] = {
                "id": conta["id"],
                "nome": conta["nome"],
                "cargo": conta["cargo"],
                "cliente_id": conta["cliente_id"],
            }
            return redirect("inicio")

    return render(request, "contas/entrar.html")


def sair(request):
    request.session.flush()
    return redirect("contas:entrar")


@so_para("Administrador")
def lista(request):
    """Lista de utilizadores (vista vw_utilizador, que não mostra o hash da password)."""
    utilizadores = consultar("SELECT * FROM vw_utilizador ORDER BY ativo DESC, data_aprovacao NULLS FIRST, nome")
    return render(request, "contas/lista.html", {"utilizadores": utilizadores})


@require_POST
@so_para("Administrador")
def aprovar(request, utilizador_id):
    eu = request.session["utilizador"]["id"]
    try:
        executar("SELECT fn_aprovar_utilizador(%s, %s)", [utilizador_id, eu], eu)
        messages.success(request, "Conta aprovada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("contas:lista")


@require_POST
@so_para("Administrador")
def desativar(request, utilizador_id):
    eu = request.session["utilizador"]["id"]
    if utilizador_id == eu:
        messages.error(request, "Não pode desativar a sua própria conta.")
        return redirect("contas:lista")
    try:
        executar("SELECT fn_utilizador_crud('DELETE', %s)", [utilizador_id], eu)
        messages.success(request, "Conta desativada.")
    except DatabaseError as erro:
        messages.error(request, mensagem_de_erro(erro))
    return redirect("contas:lista")
