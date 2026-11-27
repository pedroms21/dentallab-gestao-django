"""
Ligação entre o Django e a base de dados (vistas, funções e procedimentos).

Regra do projeto:
  * LER      -> vistas (vw_...)                          com consultar()
  * ESCREVER -> funções (fn_..._crud) e procedimentos (pr_...)  com executar()
As regras de negócio ficam na BD (funções, procedimentos e triggers);
o Django só as chama e mostra o resultado.
"""
from django.db import connection, transaction


def consultar(sql, parametros=None):
    """Corre um SELECT e devolve uma lista de dicionários (um por linha)."""
    with connection.cursor() as cursor:
        cursor.execute(sql, parametros or [])
        colunas = [coluna[0] for coluna in cursor.description]
        return [dict(zip(colunas, linha)) for linha in cursor.fetchall()]


def executar(sql, parametros=None, utilizador_id=None):
    """
    Corre uma função (SELECT fn_...) ou um procedimento (CALL pr_...) numa transação.
    Antes, diz à BD quem é o utilizador, para o trigger de auditoria o registar.
    Devolve o primeiro valor do resultado (ex.: o id devolvido por uma função CRUD).
    Se a BD fizer RAISE EXCEPTION, dá erro (DatabaseError) e nada fica gravado.
    """
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("CALL pr_definir_utilizador(%s)", [utilizador_id])
            cursor.execute(sql, parametros or [])
            if cursor.description:  # os procedimentos (CALL) não devolvem nada
                return cursor.fetchone()[0]
    return None


def mensagem_de_erro(erro):
    """Devolve só a mensagem escrita no RAISE EXCEPTION (sem o texto técnico à volta)."""
    diag = getattr(erro.__cause__, "diag", None)
    if diag is None:
        return str(erro)
    # erro de uma restrição da tabela (CHECK, UNIQUE...): a mensagem do PostgreSQL vem em inglês
    if diag.constraint_name:
        return f"Os dados não respeitam a regra {diag.constraint_name} da base de dados."
    # erro de um RAISE EXCEPTION das nossas funções, procedimentos ou triggers
    return diag.message_primary or str(erro)


def vazio_para_none(texto):
    """Os campos vazios de um formulário vão para a BD como NULL."""
    texto = (texto or "").strip()
    return texto or None
