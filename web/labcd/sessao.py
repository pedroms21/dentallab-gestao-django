from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect

from labcd.bd import consultar


LABORATORIO = ("Administrador", "Colaborador")


def so_para(*cargos):
    def decorador(view):
        @wraps(view)
        def envolvida(request, *args, **kwargs):
            utilizador = request.session.get("utilizador")

            if not utilizador:
                return redirect("contas:entrar")

            if cargos and utilizador["cargo"] not in cargos:
                messages.error(request, "Não tem permissão para abrir essa página.")
                return redirect("inicio")

            return view(request, *args, **kwargs)

        return envolvida

    return decorador


login_obrigatorio = so_para()


def utilizador_na_sessao(request):
    utilizador = request.session.get("utilizador")
    por_ler = 0

    if utilizador:
        resultado = consultar(
            """
            SELECT count(*) AS total
            FROM notificacao
            WHERE utilizador_id = %s
              AND data_leitura IS NULL
            """,
            [utilizador["id"]],
        )
        por_ler = resultado[0]["total"] if resultado else 0

    return {"utilizador": utilizador, "por_ler": por_ler}