# ABD-Lab-CD

Sistema de gestão de um laboratório de prótese dentária, desenvolvido com Django e PostgreSQL.

A aplicação gere clínicas, utilizadores, ordens de trabalho, produção, notificações e auditoria. As regras de negócio e a estrutura dos dados são definidas na base de dados PostgreSQL.

## Estrutura do projeto

```text
ABD-Lab-CD/
├── .gitignore
├── README.md
├── relatorio/
│   ├── imagens/                 Capturas de ecrã do projeto
│   ├── provas/                  Provas e resultados de execução
│   ├── gerar_relatorio.py       Gera o relatório em PDF
│   ├── modelo.html              Modelo do relatório
│   └── Relatorio_Ficha8_ABD.pdf Relatório da ficha anterior
├── sql/
│   ├── script_completo.sql      Script de criação da base de dados
│   ├── dados_exemplo.sql        Dados de exemplo para experimentar
│   └── testes/                  Testes SQL
└── web/
    ├── clientes/                Clínicas e pedidos de alteração de dados
    ├── comunicacao/             Notificações, comentários, ficheiros e auditoria
    ├── contas/                  Login e gestão de utilizadores
    ├── labcd/                   Configuração, URLs e ligação à base de dados
    ├── ordens/                  Ordens de trabalho e estados
    ├── producao/                Tipos de trabalho, trabalhos e etapas
    ├── templates/               Templates partilhados
    ├── .env.example             Exemplo de configuração da base de dados
    ├── manage.py                Comandos de gestão do Django
    └── requirements.txt         Dependências Python
```

`web/.env` contém as credenciais locais da base de dados e não deve ser incluído no repositório. `web/db.sqlite3` é um ficheiro local; a aplicação usa PostgreSQL como base de dados principal.
## Requisitos

- Python
- PostgreSQL
- pgAdmin ou outra ferramenta para executar scripts SQL

## Criar a base de dados

1. No pgAdmin, cria uma base de dados chamada `abd_lab_cd`.
2. Abre o **Query Tool** dessa base de dados.
3. Abre e executa `sql/script_completo.sql`.
4. Opcionalmente, executa `sql/dados_exemplo.sql` para carregar dados de teste.

O script completo cria as tabelas, vistas, funções, procedimentos, triggers e dados iniciais.

## Preparar e executar a aplicação

No terminal, entra na pasta `web/` e executa:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edita o ficheiro `.env` com os dados de acesso ao PostgreSQL e inicia a aplicação:

```powershell
python manage.py runserver
```

Abre [http://localhost:8000](http://localhost:8000) no navegador.

Não é necessário executar `migrate`. Os models do Django têm `managed = False`; o esquema da base de dados é criado através do script SQL.

## Contas de teste

As contas seguintes estão disponíveis depois de executar os dados de exemplo, se estes incluírem essas contas:

| Email | Password | Perfil |
|---|---|---|
| `admin@dentallab.local` | `Admin#2026` | Administrador |
| `ana@dentallab.local` | `Admin#2026` | Colaborador |
| `clinica.teste@dentallab.local` | `Clinica#2026` | Clínica |

## Comunicação entre Django e PostgreSQL

A aplicação comunica com a base de dados através de `web/labcd/bd.py`:

- `consultar()` executa consultas SQL de leitura e devolve os resultados como dicionários.
- `executar()` executa funções e procedimentos SQL dentro de uma transação e define o utilizador da sessão para a auditoria.

Em runtime, as views usam SQL direto através destas funções; não fazem consultas com `.objects...`.

As leituras usam vistas da base de dados, como `vw_cliente` e `vw_ordem_trabalho`. As operações de escrita chamam funções `fn_*` ou procedimentos `pr_*`. Os triggers são executados automaticamente pela base de dados quando ocorrem as operações correspondentes.

## Funcionalidades da base de dados

O script SQL inclui:

- Gestão de clínicas e utilizadores.
- Ordens de trabalho, estados e materiais recebidos.
- Tipos de trabalho, etapas e progresso da produção.
- Ficheiros, comentários e notificações.
- Registo de auditoria.
- Funções, procedimentos e triggers para aplicar regras de negócio e manter os registos.

## Testes SQL

Os ficheiros em `sql/testes/` permitem verificar operações e regras da base de dados. Consulta cada ficheiro para saber que cenários cobre e se as alterações são revertidas no final.

## Relatório e materiais de apoio

A pasta `relatorio/` contém relatórios, provas e imagens associados ao projeto.

