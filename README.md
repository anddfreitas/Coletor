# Coletor de Dados — Futebol

Script de coleta de dados históricos de futebol para alimentação do banco de dados
do sistema preditivo. Coleta dados da API-Football e do FBref (via soccerdata).

## Pré-requisitos

- Python 3.11+
- Conta no Supabase (banco compartilhado entre os desenvolvedores)
- Chave da API-Football (plano gratuito: 100 req/dia)

## Instalação

```bash
# Clone o repositório
git clone <url-do-repositorio>
cd <nome-do-repositorio>

# Crie o ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Instale as dependências
pip install -r requirements.txt

# Configure as variáveis de ambiente
cp .env.example .env
# Edite o .env com suas chaves reais
```

## Banco de dados

Execute o arquivo `schema.sql` no Supabase antes de rodar o coletor pela primeira vez.
Acesse o painel do Supabase → SQL Editor → cole e execute o conteúdo do schema.sql.

## Como rodar

```bash
python main.py
```

## Fontes de dados

| Fonte | Dados coletados | Tabelas no banco |
|---|---|---|
| API-Football | Fixtures, estatísticas, escalações, classificação | raw_api_football_* |
| FBref (soccerdata) | xG e xGA por time/temporada | raw_fbref_xg |

## Branches

- `main` — versão estável
- `feature/implementacao` — desenvolvimento ativo
