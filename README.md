# Sistema de Gestão Financeira — PostgreSQL, Streamlit & Telegram Alerts

Aplicação **full-stack** em **Python** e **PostgreSQL** voltada ao controle de fluxo de caixa, governança de limites orçamentários, análise de despesas por categoria e envio automatizado de alertas de vencimento via **Telegram Bot API**.

> Todos os dados presentes em `sql/02_seed_inicial.sql` são **100% sintéticos (mock data)** criados exclusivamente para demonstração e testes de integridade.

---

## Arquitetura da Solução

```mermaid
flowchart TD
    subgraph DB["Camada de Dados (PostgreSQL)"]
        T1["categorias"]
        T2["receitas"]
        T3["despesas"]
        T4["limites_orcamento"]
    end

    subgraph APP["Camada de Aplicação (Python)"]
        DAL["db.py<br/>SQLAlchemy + Parameterized Queries + CTEs"]
        UI["app.py<br/>Interactive Dashboard (Streamlit)"]
        BOT["alertas.py<br/>Automated Notification Script"]
    end

    subgraph EXT["Integração Externa"]
        TG["Telegram Bot API<br/>Push Alerts"]
    end

    DB <--> DAL
    DAL <--> UI
    DAL --> BOT
    UI -.->|"Disparo Manual"| BOT
    BOT -->|"HTTP POST (JSON)"| TG
```

---

## Principais Funcionalidades

### 1. Modelagem Relacional e Governança de Dados (`sql/`)
* **Schema & Constraints (`01_schema_financeiro.sql`):** Modelagem normalizada em **PostgreSQL** utilizando `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `CHECK` (validação de domínio e valores positivos) e **B-Tree indexes** estratégicos para consultas por data de vencimento e status.
* **Synthetic Seed (`02_seed_inicial.sql`):** Carga inicial com dados fictícios realistas para validação rápida do fluxo completo.
* **Analytical Queries (`03_consultas_gestao.sql`):** Consultas com **CTEs (Common Table Expressions)**, `COALESCE`, agregações condicionais (`CASE WHEN`) e cálculos de representatividade percentual por categoria.
* **Data Quality & Audit (`04_auditoria_e_integridade.sql`):** Rotina dedicada para conferência de volumetria, detecção de duplicidades e verificação de integridade referencial.
* **Safe Reset (`05_limpar_dados_ficticios.sql`):** Limpeza dos lançamentos de teste com `TRUNCATE ... RESTART IDENTITY`, preservando o catálogo de categorias.

### 2. Camada de Persistência Segura (`db.py`)
* Conexão gerenciada via **SQLAlchemy** (`URL.create`) com suporte nativo a senhas com caracteres especiais e **fallback** automático entre os drivers `psycopg` e `pg8000`.
* Uso estrito de **parameterized queries** (`sqlalchemy.text` com bind parameters) para prevenção de **SQL Injection**.

### 3. Dashboard Interativo (`app.py`)
* Interface desenvolvida em **Streamlit** com conexão configurável na barra lateral (**session state**).
* **KPI Cards:** Receitas, despesas totais/pendentes, saldo líquido e teto disponível para lazer com barra de progresso dinâmica.
* **CRUD & Baixa Rápida:** Cadastro de novas receitas e despesas via formulários validados e atualização instantânea de status para `Pago`.
* **Expense Breakdown:** Gráficos e tabelas analíticas destacando oportunidades de corte em categorias não essenciais.

### 4. Bot de Notificações Automatizadas (`alertas.py`)
* Identifica contas atrasadas ou com vencimento próximo (janela de até 4 dias) diretamente no **PostgreSQL**.
* Envia relatórios formatados em HTML via **Telegram Bot API** utilizando exclusivamente **environment variables** (`.env`), podendo ser acionado pelo **dashboard** ou agendado via **cron / Windows Task Scheduler**.

---

## Tech Stack

* **Database:** PostgreSQL
* **Backend / Data Layer:** Python 3.11+, SQLAlchemy, Pandas, `psycopg` / `pg8000`
* **Frontend / Dashboard:** Streamlit
* **Automation & Integration:** Telegram Bot API (`urllib.request` / JSON payload)

---

## Estrutura do Repositório

```text
sistema-gestao-financeira-postgres-streamlit/
├── sql/
│   ├── 01_schema_financeiro.sql         # DDL: tabelas, constraints e indexes
│   ├── 02_seed_inicial.sql              # DML: categorias e dados fictícios de teste
│   ├── 03_consultas_gestao.sql          # Queries analíticas com CTEs e KPIs
│   ├── 04_auditoria_e_integridade.sql   # Checks de qualidade e integridade referencial
│   └── 05_limpar_dados_ficticios.sql    # Reset seguro dos dados de demonstração
├── app.py                               # Interface web interativa (Streamlit)
├── db.py                                # Data Access Layer (SQLAlchemy + PostgreSQL)
├── alertas.py                           # Script de alertas via Telegram Bot API
├── .env.example                         # Template seguro de environment variables
├── .gitignore                           # Proteção contra versionamento de .env e caches
├── requirements.txt                     # Dependências Python
└── README.md
```

---

## Como Executar Localmente

### 1. Preparar o Banco de Dados (PostgreSQL)
Crie o banco `controle_financeiro` e execute os scripts SQL na ordem:
```sql
CREATE DATABASE controle_financeiro;
```
Em seguida, conectado ao banco `controle_financeiro`, execute:
1. `sql/01_schema_financeiro.sql`
2. `sql/02_seed_inicial.sql` *(opcional, para popular com dados de demonstração)*
3. `sql/04_auditoria_e_integridade.sql` *(opcional, para validar a carga)*

### 2. Configurar o Ambiente Python
```bash
git clone https://github.com/Robertfbs/sistema-gestao-financeira-postgres-streamlit.git
cd sistema-gestao-financeira-postgres-streamlit

python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configurar as Environment Variables
Copie o arquivo `.env.example` para `.env` e informe suas credenciais locais do PostgreSQL e do seu bot criado no `@BotFather`:
```bash
cp .env.example .env
```

### 4. Iniciar o Dashboard e Testar Alertas
```bash
# Subir o dashboard interativo
streamlit run app.py

# Testar o disparo de alertas via CLI
python alertas.py
```

---

## Segurança e Privacidade
* Todas as credenciais de banco de dados e tokens do Telegram são lidos exclusivamente via **environment variables** / `.env` (ignorado pelo `.gitignore`).
* Nenhuma senha, token ou dado financeiro real está incluído neste repositório.
