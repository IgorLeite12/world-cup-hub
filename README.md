# World Cup Intelligence Hub

> Um projeto de análise de dados das Copas do Mundo da FIFA com automação web, persistência SQL e insights de IA.

##  Índice

- [Visão Geral](#visao-geral)
- [Funcionalidades](#funcionalidades)
- [Arquitetura](#arquitetura)
- [Pré-requisitos](#pre-requisitos)
- [Configuração](#configuracao)
- [Execução](#execucao)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [APIs e Serviços Utilizados](#apis-e-servicos-utilizados)

---

##  Visão Geral

Este projeto é um protótipo de "Hub de Inteligência" que analisa dados históricos e atuais das Copas do Mundo da FIFA. O pipeline automatizado coleta dados de múltiplas fontes (API e Web Scraping), processa-os de forma inteligente e fornece insights automatizados usando LLM.

##  Funcionalidades

### **Tarefa 1: Consumo de Dados (API & Pandas)**
-  Consumo de API Football-Data.org
-  Limpeza de dados inconsistentes (partidas não-finalizadas)
-  Cálculo de estatísticas (média de gols, TOP 5 vitórias)
-  Exportação para CSV

### **Tarefa 2: Web Scraping (Selenium)**
-  Navegação no site oficial da FIFA
-  Aceitação automática de cookies
-  Scroll automático até botão "Show full rankings"
-  Extração do TOP 10 do Ranking Mundial
-  Exportação para CSV
-  **Modo Headless**: Roda sem interface gráfica (para remover e visualizar a automação, ver [Nota Técnica](#notas-tecnicas))

### **Tarefa 3: Persistência (PostgreSQL)**
-  Docker Compose com PostgreSQL
-  Upsert idempotente (evita duplicação)
-  Cruzamento de dados: Copa + Ranking FIFA
-  Normalização de nomes de seleções (USA → United States)

### **Tarefa 4: Integração com LLM (Groq API)**
-  Análise automática das TOP 3 seleções
-  Geração de insights com IA
-  Exportação para TXT

---

##  Arquitetura

O projeto segue os princípios **SOLID** e **Clean Architecture**:

```
┌─────────────────────────────────────────────────────┐
│                   Presentation Layer                 │
│                     (main.py)                        │
└─────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────┐
│                  Application Layer                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │ Task1       │  │ Task2       │  │ Task3       │ │
│  │ Service     │  │ Service     │  │ Service     │ │
│  └─────────────┘  └─────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────┐
│                   Domain Layer                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │ WorldCup    │  │ Database    │  │ Agent       │ │
│  │ Service     │  │ Service     │  │ Service     │ │
│  └─────────────┘  └─────────────┘  └─────────────┘ │
└─────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────┐
│                 Infrastructure Layer                 │
│   API, Selenium, PostgreSQL, Groq API               │
└─────────────────────────────────────────────────────┘
```

### Decisões de Arquitetura

1. **Separação de Responsabilidades**: Cada serviço tem uma única responsabilidade (Single Responsibility Principle)
2. **Injeção de Dependência**: Serviços são injetados, não criados internamente
3. **Idempotência**: Upsert + TRUNCATE para recargas seguras
4. **Normalização**: Mapeamento de nomes (USA ↔ United States)
5. **Headless Mode**: Selenium Chrome roda em modo headless para ambientes Docker

---

##  Pré-requisitos

- Python 3.11+
- Docker e Docker Compose
- Chaves de API:
  - [API Football-Data.org](https://www.football-data.org)
  - [Groq API](https://console.groq.com) (para Tarefa 4)

---

## ️ Configuração

### **1. Clonar o repositório**

```bash
git clone https://github.com/IgorLeite12/world-cup-hub
```

### **2. Criar ambiente virtual**

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

### **3. Instalar dependências**

```bash
pip install -r requirements.txt
```

### **4. Configurar variáveis de ambiente**

Crie um arquivo `.env` na raiz do projeto:

```env
# API Football-Data.org
API_KEY=sua-chave-aqui

# Groq API (para Tarefa 4)
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxx
GROQ_MODEL=openai/gpt-oss-20b

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=worldcup_db
```

**Obtendo a API Key:**
- **Football-Data.org**: Registre-se em https://www.football-data.org/register
- **Groq**: Acesse https://console.groq.com/keys

---

## 🚀 Execução

### **Opção A: Rodar Localmente**

```bash
# Iniciar PostgreSQL
docker compose up -d db

# Executar todas as tarefas
python main.py
```

### **Opção B: Rodar com Docker**

```bash
# Construir e rodar tudo
docker compose up --build

# Ou rodar em background
docker compose up --build -d
```

### **Saídas Geradas**

```
output/
├── result_world_cup_2026.csv  # Tarefa 1: Estatísticas da Copa
├── fifa_ranking.csv           # Tarefa 2: TOP 10 Ranking FIFA
└── llm_analysis.txt           # Tarefa 4: Análise da IA
```

---

## 📁 Estrutura do Projeto

```
desafio-jr/
├── main.py                          # Entry point - orquestra todas as tarefas
├── requirements.txt                 # Dependências Python
├── Dockerfile                       # Imagem Docker
├── docker-compose.yml               # Orquestração de serviços
├── .env.example                     # Template de variáveis de ambiente
├── README.md                        # Este arquivo
│
├── services/
│   ├── __init__.py
│   ├── world_cup_service.py         # Tarefa 1: API + Pandas
│   ├── fifa_ranking_service.py      # Tarefa 2: Selenium Scraping
│   ├── database_service.py          # PostgreSQL operations
│   ├── insert_database_service.py   # Tarefa 3: Orquestração SQL
│   └── agent_service.py             # Tarefa 4: Groq API
│
├── utils/
│   ├── __init__.py
│   └── urls.py                      # URLs das APIs
│
├── output/                          # Arquivos gerados
│   ├── result_world_cup_2026.csv
│   ├── fifa_ranking.csv
│   └── llm_analysis.txt
│
└── .venv/                          # Ambiente virtual (gitignore)
```

---

## 🔌 APIs e Serviços Utilizados

| Serviço | URL | Uso |
|---------|-----|-----|
| Football-Data.org | https://api.football-data.org | Dados da Copa 2026 |
| FIFA | https://inside.fifa.com | Ranking Mundial |
| PostgreSQL | postgres:15-alpine | Persistência de dados |
| Groq | https://console.groq.com | Geração de insights com IA |

---

## 📝 Notas Técnicas

- **Normalização**: Nomes como "USA" são normalizados para "United States" para match correto entre APIs
- **Idempotência**: Tabela truncada antes de cada execução para evitar duplicação de registros
- **Upsert Pattern**: Verifica existência antes de inserir, atualiza se já existir
- **Modo Headless**: Selenium Chrome roda sem interface gráfica (`--headless`) para ambientes Docker/CI. **Para visualizar a automação**: remova esta linha em `services/fifa_ranking_service.py` (linha ~32):
  ```python
  chrome_options.add_argument("--headless")
  ```

---