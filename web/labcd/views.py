from django.shortcuts import render

from .bd import consultar
from .sessao import login_obrigatorio


@login_obrigatorio
def inicio(request):
    utilizador = request.session["utilizador"]

    if utilizador["cliente_id"]:
        resumo = consultar(
            """SELECT v.estado, count(*) AS total
               FROM vw_ordem_trabalho v JOIN ordem_trabalho o ON o.id = v.id
               WHERE o.cliente_id = %s
               GROUP BY v.estado ORDER BY v.estado""",
            [utilizador["cliente_id"]],
        )
    else:
        resumo = consultar(
            "SELECT estado, count(*) AS total FROM vw_ordem_trabalho GROUP BY estado ORDER BY estado"
        )

    contexto = {
        "resumo": resumo,
        "total_ordens": sum(linha["total"] for linha in resumo),
    }

    if utilizador["cargo"] == "Administrador":
        kpis = consultar(
            """
            SELECT
                (SELECT count(*) FROM vw_ordem_trabalho WHERE estado = 'Em avaliação') AS em_avaliacao,
                (SELECT count(*) FROM vw_ordem_trabalho
                 WHERE prazo_entrega IS NOT NULL
                   AND prazo_entrega <= CURRENT_DATE + INTERVAL '3 days'
                   AND estado NOT IN ('Concluído', 'Entregue', 'Rejeitado')) AS prazos_urgentes,
                (SELECT count(*) FROM vw_utilizador
                 WHERE ativo = TRUE AND data_aprovacao IS NULL) AS contas_pendentes,
                (SELECT count(*) FROM vw_alteracao_cliente
                 WHERE estado = 'pendente') AS alteracoes_pendentes,
                (SELECT count(*) FROM vw_cliente WHERE ativo = TRUE) AS clinicas_ativas,
                (SELECT count(*) FROM vw_trabalho WHERE etapa_atual IS NOT NULL) AS trabalhos_ativos
            """
        )[0]

        proximas_entregas = consultar(
            """
            SELECT id, cliente, estado, prazo_entrega,
                   (prazo_entrega < CURRENT_DATE) AS atrasada
            FROM vw_ordem_trabalho
            WHERE prazo_entrega IS NOT NULL
              AND estado NOT IN ('Concluído', 'Entregue', 'Rejeitado')
            ORDER BY prazo_entrega ASC, id ASC
            LIMIT 5
            """
        )

        ultimas_auditorias = consultar(
            """
            SELECT r.id, r.data_hora, u.nome AS utilizador_nome,
                   r.acao, r.entidade_afetada, r.id_entidade_afetada
            FROM registo_auditoria r
            LEFT JOIN utilizador u ON u.id = r.utilizador_id
            ORDER BY r.id DESC
            LIMIT 5
            """
        )

        contexto.update({
            "kpis": kpis,
            "proximas_entregas": proximas_entregas,
            "ultimas_auditorias": ultimas_auditorias,
        })

    return render(request, "inicio.html", contexto)