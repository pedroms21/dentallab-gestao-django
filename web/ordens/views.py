from pathlib import Path
import uuid

from django.conf import settings
from django.contrib import messages
from django.db import DatabaseError, transaction
from django.http import FileResponse, Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from labcd.bd import consultar, executar, mensagem_de_erro, vazio_para_none
from labcd.sessao import LABORATORIO, login_obrigatorio, so_para


def _media_root():
    return Path(getattr(settings, "MEDIA_ROOT", "") or (Path(settings.BASE_DIR) / "media"))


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
        data_proxima_consulta = vazio_para_none(dados.get("data_proxima_consulta"))

        try:
            if not tipos_sel:
                raise ValueError

            idade = int(dados["idade"]) if dados.get("idade") else None
            trabalhos_novos = []
            for idx, (tipo_id, natureza, cor, dentes_txt) in enumerate(
                zip(tipos_sel, naturezas, cores, dentes_lista)
            ):
                tipos_fich = dados.getlist(f"tipo_ficheiro_{idx}")
                fichs = request.FILES.getlist(f"ficheiros_{idx}")
                if len(tipos_fich) != len(fichs):
                    raise ValueError
                trabalhos_novos.append((
                    tipo_id,
                    natureza,
                    vazio_para_none(cor),
                    _texto_para_dentes(dentes_txt),
                    list(zip(tipos_fich, fichs)),
                ))

            ficheiros_guardados = []
            try:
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

                    if data_proxima_consulta:
                        executar(
                            "UPDATE ordem_trabalho SET data_proxima_consulta = %s WHERE id = %s",
                            [data_proxima_consulta, ordem_id],
                            utilizador["id"],
                        )

                    for tipo_id, natureza, cor, dentes, anexos in trabalhos_novos:
                        trabalho_id = executar(
                            "SELECT fn_trabalho_crud('CREATE', NULL, %s, %s, %s, %s, %s::smallint[])",
                            [ordem_id, tipo_id, natureza, cor, dentes],
                            utilizador["id"],
                        )

                        if anexos:
                            pasta_destino = _media_root() / "encomendas" / str(ordem_id) / f"trabalho_{trabalho_id}"
                            pasta_destino.mkdir(parents=True, exist_ok=True)
                            for tipo_ficheiro_id, ficheiro in anexos:
                                nome_original = Path(ficheiro.name).name[:255]
                                nome_disco = f"{uuid.uuid4().hex}_{nome_original}"
                                caminho_absoluto = pasta_destino / nome_disco
                                with caminho_absoluto.open("wb+") as destino:
                                    for bloco in ficheiro.chunks():
                                        destino.write(bloco)
                                ficheiros_guardados.append(caminho_absoluto)
                                caminho_relativo = f"encomendas/{ordem_id}/trabalho_{trabalho_id}/{nome_disco}"
                                executar(
                                    """INSERT INTO ficheiro
                                           (tipo_ficheiro_id, ordem_trabalho_id, trabalho_id, carregado_por,
                                            nome, localizacao, data_carregamento)
                                       VALUES (%s, NULL, %s, %s, %s, %s, NOW())""",
                                    [
                                        int(tipo_ficheiro_id),
                                        trabalho_id,
                                        utilizador["id"],
                                        nome_original,
                                        caminho_relativo,
                                    ],
                                    utilizador["id"],
                                )
            except Exception:
                for caminho in ficheiros_guardados:
                    caminho.unlink(missing_ok=True)
                raise

            messages.success(
                request,
                f"Encomenda n.º {ordem_id} enviada para validação com {len(trabalhos_novos)} trabalho(s).",
            )
            return redirect("ordens:detalhe", ordem_id=ordem_id)
        except ValueError:
            messages.error(request, "Verifique os dados: a idade e os dentes têm de ser números válidos e todos os ficheiros adicionados têm de estar preenchidos.")
        except DatabaseError as erro:
            messages.error(request, mensagem_de_erro(erro))

    tipos = consultar("SELECT id, nome FROM tipo_trabalho WHERE ativo = TRUE ORDER BY nome")
    tipos_ficheiro = consultar("SELECT id, designacao FROM tipo_ficheiro ORDER BY designacao")
    return render(request, "ordens/nova.html", {
        "tipos": tipos,
        "tipos_ficheiro": tipos_ficheiro,
    })


@login_obrigatorio
def detalhe(request, ordem_id):
    utilizador = request.session["utilizador"]

    if utilizador["cliente_id"] and not consultar(
        "SELECT 1 FROM ordem_trabalho WHERE id = %s AND cliente_id = %s",
        [ordem_id, utilizador["cliente_id"]],
    ):
        messages.error(request, "Encomenda não encontrada.")
        return redirect("ordens:lista")

    linhas = consultar(
        """SELECT v.*, o.data_proxima_consulta AS proxima_consulta
           FROM vw_ordem_trabalho v
           JOIN ordem_trabalho o ON o.id = v.id
           WHERE v.id = %s""",
        [ordem_id],
    )
    if not linhas:
        messages.error(request, "Encomenda não encontrada.")
        return redirect("ordens:lista")

    trabalhos = consultar("SELECT * FROM vw_trabalho WHERE ordem_trabalho_id = %s ORDER BY id", [ordem_id])
    ficheiros_trabalhos = consultar(
        """SELECT f.id, f.trabalho_id, f.nome, f.data_carregamento,
                  tf.designacao AS tipo_ficheiro
           FROM ficheiro f
           JOIN trabalho t ON t.id = f.trabalho_id
           JOIN tipo_ficheiro tf ON tf.id = f.tipo_ficheiro_id
           WHERE t.ordem_trabalho_id = %s AND f.eliminado_em IS NULL
           ORDER BY f.trabalho_id, f.data_carregamento DESC""",
        [ordem_id],
    )
    por_trabalho = {}
    for f in ficheiros_trabalhos:
        por_trabalho.setdefault(f["trabalho_id"], []).append(f)
    for t in trabalhos:
        t["ficheiros"] = por_trabalho.get(t["id"], [])

    return render(request, "ordens/detalhe.html", {
        "ordem": linhas[0],
        "trabalhos": trabalhos,
        "estados": consultar("SELECT id, designacao FROM estado_ordem ORDER BY id"),
        "do_laboratorio": utilizador["cargo"] in LABORATORIO,
    })


@login_obrigatorio
def descarregar_ficheiro(request, ordem_id, ficheiro_id):
    utilizador = request.session["utilizador"]

    if utilizador["cliente_id"] and not consultar(
        "SELECT 1 FROM ordem_trabalho WHERE id = %s AND cliente_id = %s",
        [ordem_id, utilizador["cliente_id"]],
    ):
        raise Http404

    linhas = consultar(
        """SELECT f.nome, f.localizacao
           FROM ficheiro f
           LEFT JOIN trabalho t ON t.id = f.trabalho_id
           WHERE f.id = %s
             AND f.eliminado_em IS NULL
             AND (f.ordem_trabalho_id = %s OR t.ordem_trabalho_id = %s)""",
        [ficheiro_id, ordem_id, ordem_id],
    )
    if not linhas:
        raise Http404

    caminho = _media_root() / linhas[0]["localizacao"]
    if not caminho.is_file():
        raise Http404

    return FileResponse(caminho.open("rb"), as_attachment=True, filename=linhas[0]["nome"])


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