# ABD — Lab CD (Ficha 8)

Trabalho de **Aplicações de Bases de Dados** sobre o projeto prático DentalLab
(Laboratório de Prótese Dentária Catarina Domingos).

| Exercício da ficha | Onde está |
|---|---|
| 1. Script de tabelas, procedimentos, funções, vistas e triggers | [sql/script_completo.sql](sql/script_completo.sql) |
| 2. Estrutura da aplicação web em Django | [web/](web/) |
| Relatório a submeter no Moodle (até 14/11/2026, 23:55) | [relatorio/Relatorio_Ficha8_ABD.pdf](relatorio/Relatorio_Ficha8_ABD.pdf) |

## Estrutura

```
ABD-Lab-CD/
├── sql/
│   ├── script_completo.sql     script de criação da BD, em 6 partes:
│   │                             1 tabelas · 2 vistas · 3 funções · 4 procedimentos (novo)
│   │                             5 triggers (novo) · 6 dados iniciais
│   ├── dados_exemplo.sql       dados para experimentar (opcional)
│   └── testes/                 testes com ROLLBACK (não deixam lixo)
├── web/                        aplicação Django
│   ├── labcd/                  projeto: settings, urls, bd.py (ligação à BD), sessao.py (login)
│   ├── contas/                 utilizadores, cargos, login
│   ├── clientes/               clínicas e pedidos de alteração de dados
│   ├── ordens/                 ordens de trabalho e estados
│   ├── producao/               tipos de trabalho, trabalhos e etapas
│   ├── comunicacao/            notificações, comentários, ficheiros, auditoria
│   └── templates/              base.html e inicio.html
└── relatorio/
    ├── Relatorio_Ficha8_ABD.pdf    O RELATÓRIO A ENTREGAR (2 páginas)
    ├── modelo.html                 texto do relatório (editável)
    ├── gerar_relatorio.py          modelo.html + prova → PDF
    ├── provas/                     saída real do teste dos triggers e procedimentos
    └── imagens/                    captura da aplicação usada no relatório
```

## Relatório

O PDF já está feito. Se mudarem o texto (`relatorio/modelo.html`), voltem a gerá-lo
(precisa do Microsoft Edge, que vem com o Windows):

```powershell
python relatorio/gerar_relatorio.py
```

A prova (`relatorio/provas/`) e a captura (`relatorio/imagens/`) são da execução de 09/11/2026.
Se mudarem os triggers ou os procedimentos, voltem a correr o teste e substituam esses ficheiros.

## 1. Criar a base de dados

1. No pgAdmin: **Databases → Create → Database…**, nome `abd_lab_cd`.
2. Abrir o **Query Tool** nessa BD, abrir `sql/script_completo.sql` e correr (F5).
   Deve terminar com `COMMIT` e sem erros.
3. (Opcional) Abrir e correr `sql/dados_exemplo.sql`, para ter dados para a aplicação.

Para recomeçar do zero: apagar a BD `abd_lab_cd`, criá-la outra vez e repetir.

### Verificar que funciona

Abrir cada ficheiro de `sql/testes/` no Query Tool e correr (F5). No separador
**Messages** cada passo diz o que aconteceu e o que era esperado, e o último
diz `Teste terminado sem problemas.` Tudo é desfeito no fim (ROLLBACK).

O mais importante para esta ficha é o `teste_triggers_procedimentos.sql`
(testa os 7 procedimentos e os 8 triggers).

## 2. Correr a aplicação Django

No terminal, dentro da pasta `web/`:

```powershell
python -m venv .venv                     # só na primeira vez
.venv\Scripts\activate
pip install -r requirements.txt          # só na primeira vez
copy .env.example .env                   # só na primeira vez; pôr a password do PostgreSQL no .env
python manage.py runserver
```

Abrir http://localhost:8000. Contas (depois do `dados_exemplo.sql`):

| Conta | Password | Cargo |
|---|---|---|
| admin@dentallab.local | Admin#2026 | Administrador |
| ana@dentallab.local | Admin#2026 | Colaborador |
| clinica.teste@dentallab.local | Clinica#2026 | Cliente (clínica) |

**Não é preciso `migrate`**: todos os models têm `managed = False` (a BD é criada pelo
script SQL, não pelo Django) e a sessão fica num cookie assinado.

### Como a aplicação usa a BD

| Para… | usa-se… | exemplo |
|---|---|---|
| ler listas | **vistas** (`consultar()` em `labcd/bd.py`) | `SELECT * FROM vw_ordem_trabalho` |
| criar / alterar | **funções** (`executar()`) | `SELECT fn_cliente_crud('CREATE', ...)` |
| ações | **procedimentos** (`executar()`) | `CALL pr_aceitar_ordem(5, 1, '2026-12-01')` |
| leituras simples | **models** (ORM do Django) | `Notificacao.objects.filter(...)` |

Os **triggers** não se chamam: disparam sozinhos. Antes de cada escrita, o `executar()`
corre `CALL pr_definir_utilizador(<id>)`, e é assim que o trigger de auditoria sabe quem fez a alteração.

Experimentar: entrar como clínica e fazer uma ordem (o admin recebe uma notificação, trigger T4)
→ entrar como admin e aceitá-la (a clínica é avisada, T3) → entrar como Ana, abrir o trabalho
em **Produção** e fazer as etapas por ordem (T6). Na última etapa a ordem passa sozinha a
"Concluído" (T7). Tudo aparece em **Auditoria** (T1).

## Triggers e procedimentos (resumo)

| | Nome | O que faz |
|---|---|---|
| T1 | `trg_<tabela>_auditoria` | INSERT/UPDATE/DELETE em 9 tabelas → `registo_auditoria` (sem o hash da password) |
| T2 | `trg_ordem_trabalho_datas` | ao mudar de estado, preenche data de início / conclusão / entrega |
| T3 | `trg_ordem_trabalho_notificar_estado` | notifica as contas da clínica quando o estado da ordem muda |
| T4 | `trg_ordem_trabalho_notificar_nova` | notifica os administradores de uma ordem nova |
| T5 | `trg_trabalho_validar_ordem` | impede juntar trabalhos a ordens rejeitadas, concluídas ou entregues |
| T6 | `trg_etapa_trabalho_validar_inicio` | uma etapa só começa se a ordem estiver aceite e as anteriores concluídas |
| T7 | `trg_etapa_trabalho_atualizar_ordem` | 1.ª etapa iniciada → ordem "Em processamento"; última concluída → "Concluído" |
| T8 | `trg_comentario_data_edicao` | preenche `data_edicao` quando o texto de um comentário muda |
| P | `pr_definir_utilizador` | diz à BD quem é o utilizador atual (para a auditoria) |
| P | `pr_mudar_estado_ordem` | muda o estado pelo nome; motivo obrigatório em "Em espera"/"Rejeitado" |
| P | `pr_aceitar_ordem` | aceita uma ordem "Em avaliação" com prazo → "Por iniciar" |
| P | `pr_definir_etapas_tipo_trabalho` | define a lista ordenada de etapas de um tipo de trabalho |
| P | `pr_iniciar_etapa` / `pr_concluir_etapa` | avançam a produção de um trabalho |
| P | `pr_marcar_notificacoes_lidas` | marca as notificações de um utilizador como lidas |

## Relação com o repositório DentalLab

As partes 1, 2, 3 e 6 do `script_completo.sql` foram copiadas (a 09/11/2026) de
`DentalLab/ModelosBaseDeDados/` (`modelofisico.sql`, `alteracoes/` e `crud/`).
As partes 4 (procedimentos) e 5 (triggers) foram feitas para esta ficha.
