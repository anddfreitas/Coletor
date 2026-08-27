# Coletor de Dados — Especificação Técnica para Geração de Código

## Instruções para o Agente de Código

Você deve implementar um script standalone de coleta de dados de futebol seguindo esta especificação.
Este script é independente do sistema preditivo principal — ele apenas alimenta o banco de dados.
Implemente na ordem exata dos módulos listados em "Ordem de Implementação".
Cada seção define contratos explícitos de entrada, saída e comportamento esperado.
Não invente estruturas, nomes de funções ou tabelas que não estejam aqui definidos.
Quando um comportamento não estiver especificado, pergunte antes de implementar.

### Regra de fim de sessão — OBRIGATÓRIO

Quando o usuário disser "fim de sessão" ou "encerrando":
1. NÃO atualizar o CLAUDE.md automaticamente durante a sessão — apenas quando solicitado
2. Atualizar o arquivo `CLAUDE.md` na raiz do projeto com o estado atual
3. O conteúdo do CLAUDE.md deve seguir exatamente o template definido na seção
   "Estrutura Inicial para Primeiro Commit — CLAUDE.md"
4. Após atualizar, exibir o bloco:

FIM DE SESSAO
CLAUDE.md atualizado com o estado atual.
Para retomar na próxima sessão, abra o Claude Code na pasta do projeto.
O Claude Code lerá o CLAUDE.md automaticamente e saberá onde parou.



A implementação está dividida em 5 estágios. Ao concluir cada estágio:
1. Listar todos os arquivos criados ou modificados naquele estágio
2. Exibir o bloco de PARADA PARA COMMIT com as instruções e a mensagem de commit exata
3. Aguardar confirmação do usuário ("pode continuar") antes de iniciar o próximo estágio
4. NÃO avançar para o próximo estágio sem confirmação explícita

Formato obrigatório do bloco de parada ao final de cada estágio:

PARADA PARA COMMIT — ESTAGIO N: nome do estágio
Arquivos prontos neste estágio: lista de arquivos
Execute no terminal:
  git add .
  git commit -m "mensagem exata do commit"
  git push
Quando terminar, responda "pode continuar" para o Estágio N+1.

---

## Contexto

Este script coleta dados históricos e atuais de jogos de futebol de duas fontes:
- **API-Football** (fonte primária): fixtures, statistics, lineups, standings
- **FBref via soccerdata** (fonte complementar): xG e xGA por time/temporada

Os dados são armazenados em tabelas brutas no Supabase, separadas por fonte.
O banco é compartilhado entre dois desenvolvedores via Supabase — nenhum dado fica local.
A interface gráfica permite acompanhar em tempo real o que está sendo inserido.

---

## Estrutura Inicial para Primeiro Commit (Git)

### Instruções para o agente de código

Este é o Estágio 0. Antes de implementar qualquer lógica, gere a estrutura inicial
do projeto para o primeiro commit no GitHub. Siga esta sequência:

```
1. Criar todos os arquivos listados abaixo
2. Gerar o conteúdo mínimo de cada arquivo (descrito nesta seção)
3. NÃO implementar nenhuma lógica de negócio ainda
4. Exibir o bloco de PARADA PARA COMMIT do Estágio 0
5. Aguardar confirmação "pode continuar" antes de iniciar o Estágio 1
```

Todo o desenvolvimento a partir do Estágio 1 acontece na branch `feature/implementacao`,
nunca na main.

---

### Arquivos do primeiro commit

#### .gitignore
```
# Ambiente
.env
*.env
venv/
.venv/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python

# IDEs
.vscode/
.idea/
*.swp
*.swo

# Sistema
.DS_Store
Thumbs.db

# Dados e cache do soccerdata
.soccerdata/
*.parquet
*.csv

# Logs
*.log
```

#### .env.example
```
# Copie este arquivo para .env e preencha com suas chaves reais
# NUNCA suba o arquivo .env para o GitHub

SUPABASE_URL=sua_url_aqui
SUPABASE_KEY=sua_chave_aqui
API_FOOTBALL_KEY=sua_chave_aqui

# Identifica de quem e a cota diaria da API-Football no banco compartilhado.
# "compartilhada" = os dois devs usam a MESMA chave da API-Football.
# Se cada um tem a SUA chave, ponha um valor proprio (ex.: anderson).
COLETA_ORIGEM=compartilhada
```

SUPABASE_KEY deve ser a chave **secret** (`sb_secret_...`) ou a legada `service_role`.
A chave publishable respeita RLS e faria todo INSERT falhar.

#### README.md
```markdown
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
```

#### requirements.txt
```
supabase==2.31.0
httpx==0.27.2
soccerdata==1.9.1
pandas==2.3.3
PyQt6==6.7.1
python-dotenv==1.0.1
```

#### schema.sql
Arquivo com todo o DDL do banco. É a FONTE DA VERDADE do schema — o DDL não é
duplicado neste documento; a seção "Módulo: database/supabase_client.py" traz apenas
o resumo das tabelas e os princípios de modelagem.
Incluir comentário no topo:
```sql
-- Coletor de Dados — Futebol
-- Execute este arquivo no SQL Editor do Supabase antes de rodar o coletor.
-- Painel Supabase → SQL Editor → cole este conteúdo → Run
```

#### main.py
```python
# Ponto de entrada da aplicação
# Implementação completa em: feature/implementacao

def main():
    pass

if __name__ == "__main__":
    main()
```

#### config.py
```python
# Configurações e constantes globais
# Implementação completa em: feature/implementacao
```

#### database/__init__.py
```python
```

#### database/supabase_client.py
```python
# Cliente Supabase — única interface com o banco de dados
# Implementação completa em: feature/implementacao
```

#### collector/__init__.py
```python
```

#### collector/api_football.py
```python
# Cliente API-Football — fonte primária de dados
# Implementação completa em: feature/implementacao
```

#### collector/fbref.py
```python
# Cliente FBref via soccerdata — fonte complementar (xG e xGA)
# Implementação completa em: feature/implementacao
```

#### core/__init__.py
```python
```

#### core/checkpoint.py
```python
# Controle de checkpoint e lógica de intervalo de datas
# Implementação completa em: feature/implementacao
```

#### core/orchestrator.py
```python
# Orquestrador do fluxo completo de coleta
# Implementação completa em: feature/implementacao
```

#### ui/__init__.py
```python
```

#### ui/app.py
```python
# Janela principal PyQt6
# Implementação completa em: feature/implementacao
```

#### ui/worker.py
```python
# QThreads de coleta (ColetaWorker e ColetaFBrefWorker)
# Implementação completa em: feature/implementacao
```

#### ui/widgets/__init__.py
```python
```

#### ui/widgets/log_panel.py
```python
# Componente reutilizável de log em tempo real
# Implementação completa em: feature/implementacao
```

#### ui/widgets/stats_panel.py
```python
# Painel de estatísticas da sessão
# Implementação completa em: feature/implementacao
```

#### CLAUDE.md

Criar na raiz do projeto (`v1/CLAUDE.md`) com o seguinte conteúdo inicial:

```markdown
# CLAUDE.md — Coletor de Dados Futebol

## Sobre este arquivo
Este arquivo é lido automaticamente pelo Claude Code ao iniciar uma sessão.
Contém o estado atual da implementação para retomada entre sessões.
Atualizado ao fim de cada sessão quando o usuário diz "fim de sessão".

## Descrição do projeto
Script standalone de coleta de dados históricos de futebol.
Fontes: API-Football (primária) e FBref via soccerdata (complementar).
Stack: Python 3.11 + PyQt6 + Supabase + httpx + soccerdata.
Banco de dados: Supabase (compartilhado entre dois desenvolvedores).
Branch de desenvolvimento: feature/implementacao

## Especificação completa
O documento de especificação completo está em: coletor_dados_futebol.md
Consultar esse documento para contratos de funções, schema do banco e regras de negócio.

## Estágio atual
Estágio: 0 — Estrutura inicial criada, aguardando commit e início da implementação.

## Arquivos implementados
Nenhum ainda — estrutura vazia criada no Estágio 0.

## Próximo passo
Após o commit do Estágio 0 e criação da branch feature/implementacao:
Iniciar Estágio 1 — implementar config.py e database/supabase_client.py

## Decisões tomadas
- LogPanel é componente reutilizável instanciado duas vezes (API-Football e FBref)
- Dois workers independentes: ColetaWorker e ColetaFBrefWorker
- Coleta por intervalo de datas com checkpoint persistido no Supabase
- Cota diária da API-Football controlada via tabela coleta_cota_diaria no Supabase
- FBref acionado por botão separado, log separado, worker separado

## Pendências e observações
Nenhuma pendência no momento.
```

Ao terminar de gerar os arquivos acima, exibir exatamente este bloco:

PARADA PARA COMMIT — ESTAGIO 0: Estrutura inicial

Arquivos prontos:
  CLAUDE.md, coletor_dados_futebol.md (especificação)
  .gitignore, .env.example, README.md, requirements.txt, schema.sql
  main.py, config.py
  database/__init__.py, database/supabase_client.py
  collector/__init__.py, collector/api_football.py, collector/fbref.py
  core/__init__.py, core/checkpoint.py, core/orchestrator.py
  ui/__init__.py, ui/app.py, ui/worker.py
  ui/widgets/__init__.py, ui/widgets/log_panel.py, ui/widgets/stats_panel.py

Execute no terminal (na raiz do projeto — v1/):

  Passo 1 — Inicializar e subir na main:
    git init
    git add .
    git commit -m "chore: estrutura inicial do projeto"

  Passo 2 — Criar repositório no GitHub em github.com (botão New repository)
             Depois conectar e subir:
    git remote add origin https://github.com/seu-usuario/nome-do-repositorio.git
    git branch -M main
    git push -u origin main

  Passo 3 — Criar branch de desenvolvimento:
    git checkout -b feature/implementacao
    git push -u origin feature/implementacao

Quando terminar os 3 passos, responda "pode continuar" para o Estágio 1.

---

### Comandos Git do dia a dia (referência para o usuário)

```bash
# Ver status dos arquivos modificados
git status

# Adicionar alterações
git add .

# Commitar com mensagem descritiva
git commit -m "feat: implementa cliente API-Football"

# Subir para o GitHub
git push

# Atualizar branch local com o que o parceiro subiu
git pull

# Ver histórico de commits
git log --oneline
```

### Prefixos de mensagem de commit recomendados

| Prefixo | Quando usar |
|---|---|
| `feat:` | Nova funcionalidade implementada |
| `fix:` | Correção de bug |
| `chore:` | Configuração, dependências, arquivos de setup |
| `refactor:` | Reorganização de código sem mudar comportamento |
| `docs:` | Alteração em README ou documentação |
| `test:` | Adição ou correção de testes |

### Como abrir o Pull Request após o Estágio 5

Quando todos os estágios estiverem commitados e o coletor estiver funcionando:

```
1. Acesse github.com → seu repositório
2. Clique em "Compare & pull request" (aparece automaticamente após o push)
   ou vá em Pull Requests → New pull request
3. Base: main  ←  Compare: feature/implementacao
4. Título sugerido: "feat: implementação completa do coletor de dados"
5. Descreva o que foi feito e clique em "Create pull request"
6. Seu parceiro revisa e aprova
7. Clique em "Merge pull request"
8. A main agora tem o coletor completo
```

---

### Template de atualização do CLAUDE.md (fim de sessão)

Quando o usuário disser "fim de sessão", sobrescrever o `CLAUDE.md` com este template
preenchido com o estado real da sessão atual:

```markdown
# CLAUDE.md — Coletor de Dados Futebol

## Sobre este arquivo
Este arquivo é lido automaticamente pelo Claude Code ao iniciar uma sessão.
Contém o estado atual da implementação para retomada entre sessões.
Atualizado ao fim de cada sessão quando o usuário diz "fim de sessão".

## Descrição do projeto
Script standalone de coleta de dados históricos de futebol.
Fontes: API-Football (primária) e FBref via soccerdata (complementar).
Stack: Python 3.11 + PyQt6 + Supabase + httpx + soccerdata.
Banco de dados: Supabase (compartilhado entre dois desenvolvedores).
Branch de desenvolvimento: feature/implementacao

## Especificação completa
O documento de especificação completo está em: coletor_dados_futebol.md
Consultar esse documento para contratos de funções, schema do banco e regras de negócio.

## Estágio atual
Estágio: [N] — [nome do estágio] — [status: em andamento | concluído]
Última sessão: [data e hora]

## Arquivos implementados
[listar cada arquivo que já tem implementação real, não vazia]
- config.py — completo
- database/supabase_client.py — completo
- collector/api_football.py — completo
- ...

## Arquivos pendentes
[listar arquivos que ainda estão vazios ou incompletos]
- core/orchestrator.py — não iniciado
- ui/app.py — não iniciado
- ...

## Próximo passo
[descrever exatamente o que deve ser feito na próxima sessão]
Exemplo: Iniciar Estágio 3 — implementar core/checkpoint.py começando pela função
calcular_intervalo_descoberto conforme contrato em "Módulo: core/checkpoint.py".

## Decisões tomadas neste projeto
- LogPanel é componente reutilizável instanciado duas vezes (API-Football e FBref)
- Dois workers independentes: ColetaWorker e ColetaFBrefWorker
- Coleta por intervalo de datas com checkpoint persistido no Supabase
- Cota diária da API-Football controlada via tabela coleta_cota_diaria no Supabase
- FBref acionado por botão separado, log separado, worker separado
[adicionar aqui qualquer decisão nova tomada durante a sessão]

## Pendências e observações
[listar bugs encontrados, dúvidas em aberto, ajustes necessários]
Exemplo:
- supabase_client.get_cota_hoje() retorna None quando não há registro — tratar no orchestrator
- Verificar se soccerdata aceita temporada no formato "2024" além de "2023-2024"
```

---

## Stack e Dependências

### Linguagem
Python 3.11+

### Variáveis de ambiente (.env)
O arquivo `.env` real nunca deve ser commitado no GitHub.
Use o `.env.example` como referência. Localmente, copie e preencha:
```
SUPABASE_URL=
SUPABASE_KEY=
API_FOOTBALL_KEY=
```

---

## Estrutura de Pastas

Gerar exatamente esta estrutura:

```
v1/
├── .env                           # local, nunca commitado (copiar de .env.example)
├── .env.example
├── .gitignore
├── CLAUDE.md                      # estado da implementação entre sessões
├── README.md
├── coletor_dados_futebol.md       # esta especificação
├── requirements.txt
├── schema.sql                     # DDL para executar no SQL Editor do Supabase
├── main.py                        # Ponto de entrada — inicializa a UI
├── config.py                      # Constantes globais e configurações
├── database/
│   ├── __init__.py
│   └── supabase_client.py         # Toda comunicação com o Supabase
├── collector/
│   ├── __init__.py
│   ├── api_football.py            # Cliente API-Football
│   └── fbref.py                   # Cliente FBref via soccerdata
├── core/
│   ├── __init__.py
│   ├── checkpoint.py              # Controle de checkpoint e cota diária
│   └── orchestrator.py            # Orquestra o fluxo completo de coleta
└── ui/
    ├── __init__.py
    ├── app.py                     # Janela principal PyQt6
    ├── worker.py                  # QThread que executa a coleta sem travar a UI
    └── widgets/
        ├── __init__.py
        ├── log_panel.py           # Painel de log reutilizável (usado por ambas as fontes)
        └── stats_panel.py         # Painel de estatísticas da sessão API-Football
```

---

## Ordem de Implementação por Estágio

Implementar nesta sequência exata. Não pular estágios. Não avançar sem confirmação do usuário.

---

### Estágio 0 — Estrutura inicial (commit na main)

Descrito na seção "Estrutura Inicial para Primeiro Commit".
Gerar todos os arquivos vazios, .gitignore, .env.example, README.md e schema.sql.
Ao concluir, exibir bloco de parada com instruções para commit na main e criação da branch.

Mensagem de commit: `chore: estrutura inicial do projeto`

---

### Estágio 1 — Configuração e banco de dados

```
1. config.py
2. database/supabase_client.py
```

Ao concluir, exibir bloco de parada.
Mensagem de commit: `feat: configuracoes e cliente Supabase`

---

### Estágio 2 — Clientes de coleta

```
3. collector/api_football.py
4. collector/fbref.py
```

Ao concluir, exibir bloco de parada.
Mensagem de commit: `feat: clientes de coleta API-Football e FBref`

---

### Estágio 3 — Lógica de orquestração

```
5. core/checkpoint.py
6. core/orchestrator.py
```

Ao concluir, exibir bloco de parada.
Mensagem de commit: `feat: checkpoint e orquestrador de coleta`

---

### Estágio 4 — Interface gráfica

```
7.  ui/widgets/log_panel.py
8.  ui/widgets/stats_panel.py
9.  ui/worker.py
10. ui/app.py
```

Ao concluir, exibir bloco de parada.
Mensagem de commit: `feat: interface grafica e workers de coleta`

---

### Estágio 5 — Integração final

```
11. main.py  (implementação completa)
```

Ao concluir, exibir bloco de parada.
Mensagem de commit: `feat: integracao final e ponto de entrada`

Após este commit, informar ao usuário que a implementação está completa e que
o próximo passo é abrir um Pull Request no GitHub de feature/implementacao para main.

---

## Módulo: config.py

### Responsabilidade
Carregar variáveis de ambiente e definir constantes globais.

### Constantes a definir

```python
# API
API_FOOTBALL_BASE_URL = "https://v3.football.api-sports.io"
API_FOOTBALL_DAILY_LIMIT = 100
API_FOOTBALL_SAFE_LIMIT = 95      # Para quando a coleta deve parar (reserva de segurança)
API_FOOTBALL_RATE_SLEEP = 0.5     # Segundos entre requisições

# Ligas disponíveis para coleta
# Chave: nome exibido na UI | Valor: league_id da API-Football
LIGAS = {
    "Brasileirão Série A": 71,
    "Brasileirão Série B": 72,
    "Copa do Brasil": 73,
    "Libertadores": 13,
    "Sul-Americana": 11,
    "Premier League": 39,
    "La Liga": 140,
    "Bundesliga": 78,
    "Serie A (ITA)": 135,
    "Ligue 1": 61,
}

# Temporadas disponíveis (anos)
TEMPORADAS = [2024, 2023, 2022, 2021, 2020]

# FBref
FBREF_RATE_SLEEP = 5.0            # Segundos entre requisições (scraping — ser conservador)

# Mapeamento liga → nome FBref
FBREF_LIGA_MAP = {
    71:  "BRA-Serie A",
    72:  "BRA-Serie B",
    39:  "ENG-Premier League",
    140: "ESP-La Liga",
    78:  "GER-Bundesliga",
    135: "ITA-Serie A",
    61:  "FRA-Ligue 1",
}

# UI
LOG_MAX_LINES = 1000              # Máximo de linhas no painel de log antes de limpar
```

---

## Módulo: database/supabase_client.py

### Responsabilidade
Única interface com o Supabase. Nenhum outro módulo importa o SDK diretamente.

### Schema SQL — schema.sql é a fonte da verdade

O DDL completo vive em `schema.sql`, na raiz do projeto. Ele NÃO é duplicado aqui:
manter duas cópias garantiria divergência. Consulte o arquivo para tipos, defaults
e constraints exatos.

Estrutura (schema v2):

| Tabela | Grão | Chave de conflito |
|---|---|---|
| `coleta_checkpoint` | liga + temporada | `(liga_id, temporada)` |
| `coleta_cota_diaria` | dia + origem da cota | `(data, origem)` |
| `dim_time` | time canônico | `time_api_id` |
| `dim_time_alias` | nome de um time numa fonte | `(fonte, alias)` |
| `raw_api_football_fixtures` | jogo | `api_fixture_id` |
| `raw_api_football_statistics` | jogo + time | `(api_fixture_id, time_api_id)` |
| `raw_api_football_lineups` | jogo + time | `(api_fixture_id, time_api_id)` |
| `raw_api_football_standings` | liga + temporada + time | `(liga_id, temporada, time_api_id)` |
| `raw_fbref_xg` | liga + temporada + nome do time | `(liga_id, temporada, time_nome)` |

Views: `vw_fbref_xg_conciliado` (xG do FBref já resolvido para `time_api_id`) e
`vw_fbref_times_sem_mapeamento` (nomes do FBref que ainda não têm alias cadastrado).

Índices explícitos: `idx_fixtures_liga_temporada_data` e `idx_fixtures_status`.
Os demais caminhos de consulta já são cobertos pelos índices implícitos das
constraints UNIQUE.

**Princípios de modelagem — não reabrir:**

- `liga_id` é COLUNA, nunca nome de tabela. Uma tabela por liga significaria 40
  tabelas, nome montado dinamicamente em todo query e `UNION` de 10 para qualquer
  consulta cross-liga — tudo isso para um volume (~19k fixtures no total) que um
  índice resolve.
- Uma tabela por FONTE. As tabelas `raw_*` são fiéis ao que cada API devolveu, sem
  reconciliação na ingestão. As fontes têm granularidade diferente (API-Football por
  jogo, FBref agregado por time/temporada).
- A ponte entre as fontes é `dim_time_alias`, resolvida em view. `raw_fbref_xg`
  continua guardando o nome exatamente como o FBref escreve.
- A cota diária é contabilizada por `(data, origem)`. Com chave da API-Football
  compartilhada entre os dois desenvolvedores, todos usam `origem='compartilhada'` e
  o contador é global. Com uma chave por dev, cada um define `COLETA_ORIGEM` no seu
  `.env`. Sem essa coluna, um dev consumiria a cota registrada do outro.


### Classe SupabaseClient — funções a implementar

```python
class SupabaseClient:

    # Checkpoint
    def get_checkpoint(self, liga_id: int, temporada: int) -> dict | None
    # Retorna linha de coleta_checkpoint ou None se não existir

    def upsert_checkpoint(self, liga_id: int, temporada: int,
                          data_mais_recente: str | None,
                          data_mais_antiga: str | None) -> None
    # Faz upsert na tabela coleta_checkpoint
    # Atualiza ultima_coleta_em com NOW()

    # Cota diária
    def get_cota_hoje(self) -> int
    # Retorna requisicoes_usadas para hoje (DATE atual)
    # Se não existir linha para hoje: retorna 0

    def incrementar_cota(self, quantidade: int = 1) -> int
    # Incrementa requisicoes_usadas para hoje em +quantidade
    # Faz upsert (insert se não existir, update se existir)
    # Retorna o novo total

    # Fixtures
    def upsert_fixture(self, fixture: dict) -> bool
    # Retorna True se inseriu novo, False se já existia (sem alterar)
    # Usar on_conflict="api_fixture_id" com ignore

    def get_fixture_ids_by_status(self, status: str,
                                   liga_id: int, temporada: int) -> list[int]
    # Retorna lista de api_fixture_id com o status informado

    def update_fixture_status(self, api_fixture_id: int,
                               status: str, gols_casa: int,
                               gols_fora: int) -> None

    def get_data_mais_recente(self, liga_id: int, temporada: int) -> str | None
    # Retorna o maior data_jogo da tabela raw_api_football_fixtures
    # para a liga/temporada informada, em formato ISO string

    def get_data_mais_antiga(self, liga_id: int, temporada: int) -> str | None
    # Retorna o menor data_jogo da tabela raw_api_football_fixtures

    # Statistics
    def upsert_statistics(self, stats: dict) -> bool
    # on_conflict="api_fixture_id,time_api_id" com ignore
    # Retorna True se inseriu novo

    def fixture_tem_statistics(self, api_fixture_id: int) -> bool
    # Verifica se já existem stats para esse fixture

    # Lineups
    def upsert_lineup(self, lineup: dict) -> bool
    # on_conflict="api_fixture_id,time_api_id" com ignore
    # Retorna True se inseriu novo

    def fixture_tem_lineup(self, api_fixture_id: int) -> bool

    # Standings
    def upsert_standings(self, standings: list[dict]) -> int
    # Faz upsert de todos os times de uma vez
    # Retorna quantidade de registros afetados

    # FBref
    def upsert_fbref_xg(self, xg_data: dict) -> bool
    # on_conflict="liga_id,temporada,time_nome" com update
    # Retorna True se inseriu novo

    def get_fbref_xg(self, liga_id: int, temporada: int) -> list[dict]
    # Retorna todos os registros de xG para uma liga/temporada

    # Dimensao de times — ponte entre as fontes
    def upsert_time(self, time_api_id: int, nome: str) -> None
    # Grava em dim_time (on_conflict="time_api_id") e registra o alias
    # fonte="api_football" numa tacada. Chamado ao gravar fixtures, onde id e
    # nome vem juntos — nao custa requisicao extra a API.

    def upsert_time_alias(self, time_api_id: int, fonte: str, alias: str) -> None
    # on_conflict="fonte,alias"

    def get_time_api_id_por_alias(self, fonte: str, alias: str) -> int | None
    # Resolve o nome de uma fonte para o time_api_id canonico.
    # Retorna None se o alias nao foi mapeado — o coletor deve logar aviso,
    # nunca adivinhar por similaridade.
```

---

## Módulo: collector/api_football.py

### Responsabilidade
Cliente HTTP para a API-Football. Cada chamada pública incrementa a cota no Supabase.

### Classe ApiFootballClient

```python
class ApiFootballClient:
    # Construtor recebe instância de SupabaseClient para controlar cota
    def __init__(self, db: SupabaseClient):
        ...
    # Header obrigatório em todas as requisições:
    # {"x-apisports-key": API_FOOTBALL_KEY}
    # Timeout: 10 segundos em todas as chamadas
    # Sleep: API_FOOTBALL_RATE_SLEEP entre chamadas
    # Após cada requisição bem-sucedida: db.incrementar_cota(1)
```

### Funções a implementar

```python
def get_fixtures_by_date(self, liga_id: int, temporada: int,
                          date: str) -> list[dict]
# GET /fixtures?league={liga_id}&season={temporada}&date={date}
# date formato: "YYYY-MM-DD"
# Retorna lista de fixtures normalizados:
# [{
#   "api_fixture_id": int,
#   "liga_id": int,
#   "temporada": int,
#   "rodada": str,
#   "data_jogo": str (ISO),
#   "status": str,           # normalizar para 'finalizado'|'agendado'|'adiado'|'cancelado'
#   "time_casa_api_id": int,
#   "time_casa_nome": str,
#   "time_fora_api_id": int,
#   "time_fora_nome": str,
#   "gols_casa": int | None,
#   "gols_fora": int | None,
# }]
# Mapeamento de status da API para status interno:
# "FT", "AET", "PEN" → "finalizado"
# "NS", "TBD"        → "agendado"
# "PST", "SUSP"      → "adiado"
# "CANC", "ABD"      → "cancelado"

def get_fixture_statistics(self, api_fixture_id: int) -> list[dict]
# GET /fixtures/statistics?fixture={api_fixture_id}
# Retorna lista com um dict por time:
# [{
#   "api_fixture_id": int,
#   "time_api_id": int,
#   "posse_bola": float | None,
#   "finalizacoes": int | None,
#   "finalizacoes_no_gol": int | None,
#   "escanteios": int | None,
#   "faltas": int | None,
#   "cartoes_amarelos": int | None,
#   "cartoes_vermelhos": int | None,
#   "passes_totais": int | None,
#   "precisao_passes": float | None,
#   "xg": float | None,
# }]
# Posse de bola vem como "45%" — converter para float 45.0
# Precisão de passes vem como "83%" — converter para float 83.0
# xG: buscar na chave "expected_goals" — se ausente ou null: retornar None

def get_fixture_lineups(self, api_fixture_id: int) -> list[dict]
# GET /fixtures/lineups?fixture={api_fixture_id}
# Retorna lista com um dict por time:
# [{
#   "api_fixture_id": int,
#   "time_api_id": int,
#   "time_nome": str,
#   "tecnico": str | None,
#   "formacao": str | None,
#   "titulares": [{"api_id": int, "nome": str, "posicao": str, "numero": int}],
#   "reservas":  [{"api_id": int, "nome": str, "posicao": str, "numero": int}],
# }]

def get_standings(self, liga_id: int, temporada: int) -> list[dict]
# GET /standings?league={liga_id}&season={temporada}
# Retorna lista com um dict por time:
# [{
#   "liga_id": int,
#   "temporada": int,
#   "time_api_id": int,
#   "time_nome": str,
#   "posicao": int,
#   "pontos": int,
#   "jogos": int,
#   "vitorias": int,
#   "empates": int,
#   "derrotas": int,
#   "gols_marcados": int,
#   "gols_sofridos": int,
#   "saldo_gols": int,
# }]

def cota_disponivel(self) -> bool
# Verifica se db.get_cota_hoje() < API_FOOTBALL_SAFE_LIMIT
# Retorna True se ainda há cota disponível

def cota_restante(self) -> int
# Retorna API_FOOTBALL_SAFE_LIMIT - db.get_cota_hoje()
```

### Comportamento de erro
- Status HTTP != 200 ou `response["errors"]` não vazio: logar erro, retornar lista vazia
- NÃO incrementar cota se a requisição falhar
- NÃO lançar exceção para cima — o orchestrator deve continuar

---

## Módulo: collector/fbref.py

### Responsabilidade
Coleta xG e xGA agregados por time e temporada via soccerdata.
Operação independente da coleta da API-Football — acionada por botão separado na UI.

### Classe FBrefClient

```python
class FBrefClient:
    # Sleep entre requisições: FBREF_RATE_SLEEP
```

### Funções a implementar

```python
def get_xg_temporada(self, liga_id: int, temporada: int,
                      callback_log: callable,
                      stop_flag: callable) -> list[dict]
# callback_log: função(mensagem: str, tipo: str) → None
#   usada para enviar mensagens ao LogPanel("FBref") da UI
# stop_flag: função() → bool
#   verificar antes de processar cada time — se True, interromper e retornar parcial
#
# Usa FBREF_LIGA_MAP para obter o nome da liga no FBref
# Se liga_id não estiver no mapa: callback_log("Liga não mapeada no FBref", "aviso") e retornar []
# Usa soccerdata.FBref(leagues=[fbref_liga], seasons=[f"{temporada-1}-{temporada}"])
# Chama reader.read_team_season_stats(stat_type="shooting")
# Para cada time no resultado:
#   Verificar stop_flag() — se True: callback_log("Coleta cancelada", "info") e retornar acumulado
#   Extrair: xg_total, xga_total, jogos
#   Calcular médias por jogo
#   Aplicar FBREF_RATE_SLEEP
#   callback_log(f"✅ {time_nome} — xG: {xg_media:.2f} / xGA: {xga_media:.2f}", "sucesso")
#
# Retorna lista de dicts no formato da tabela raw_fbref_xg:
# [{
#   "liga_id": int,
#   "temporada": int,
#   "time_nome": str,
#   "xg_total": float,
#   "xga_total": float,
#   "xg_media_por_jogo": float,
#   "xga_media_por_jogo": float,
#   "jogos": int,
# }]
```

### Comportamento de erro
- Envolver toda chamada ao soccerdata em try/except
- Se falhar: chamar callback_log com mensagem de aviso e retornar []
- Nunca travar a thread

---

## Módulo: core/checkpoint.py

### Responsabilidade
Calcular o intervalo de datas a coletar com base no checkpoint salvo no Supabase.
Esta é a lógica central que garante que nenhum jogo seja perdido entre coletas.

### Funções a implementar

```python
def calcular_intervalo_descoberto(checkpoint: dict | None,
                                   agora: datetime) -> tuple[datetime, datetime] | None
# Calcula o intervalo de datas que ainda não foi coletado (jogos novos/perdidos)
#
# Se checkpoint is None (primeira coleta):
#   → retornar (agora - 1 dia, agora)  [apenas o dia atual]
#
# Se checkpoint existe:
#   inicio = checkpoint["data_mais_recente"]  (último jogo registrado)
#   fim    = agora
#   Se fim - inicio < 1 hora: retornar None  (intervalo irrelevante)
#   → retornar (inicio, fim)
#
# Esse intervalo captura:
#   - Jogos que não haviam terminado na última coleta
#   - Jogos de dias que passaram desde a última coleta
#   - Jogos agendados que foram finalizados

def gerar_datas_intervalo(inicio: datetime, fim: datetime) -> list[str]
# Gera lista de datas (formato "YYYY-MM-DD") entre inicio e fim inclusive
# Ordenadas do mais recente para o mais antigo
# Exemplo: inicio=2024-08-20, fim=2024-08-26
# → ["2024-08-26", "2024-08-25", "2024-08-24",
#    "2024-08-23", "2024-08-22", "2024-08-21", "2024-08-20"]

def gerar_datas_retroativas(data_mais_antiga: datetime | None,
                             limite: int = 365) -> list[str]
# Gera lista de datas anteriores à data_mais_antiga para coleta retroativa
# Se data_mais_antiga is None: começa de ontem
# Ordenadas do mais recente para o mais antigo
# Máximo de 'limite' datas geradas por chamada
# Formato "YYYY-MM-DD"

def deve_reprocessar_agendados(checkpoint: dict | None) -> bool
# Retorna True se existem fixtures com status "agendado" no banco
# que possam ter sido finalizados desde a última coleta
# Lógica: se ultima_coleta_em > 3 horas atrás → True
```

---

## Módulo: core/orchestrator.py

### Responsabilidade
Orquestrar o fluxo completo de coleta. Recebe callbacks para comunicar progresso à UI em tempo real.

### Assinatura principal

```python
def executar_coleta(
    liga_id: int,
    temporada: int,
    db: SupabaseClient,
    api: ApiFootballClient,
    callback_log: callable,      # função(mensagem: str, tipo: str) → None
    callback_stats: callable,    # função(stats: dict) → None
    callback_progresso: callable, # função(atual: int, total: int) → None
    stop_flag: callable,         # função() → bool — retorna True se usuário cancelou
) -> dict                        # resumo final da sessão
```

### Tipos de log (parâmetro `tipo` do callback_log)
```python
"sucesso"   # ✅ — item inserido com sucesso
"aviso"     # ⚠️  — item não encontrado ou dado ausente
"erro"      # ❌ — falha em requisição
"info"      # ℹ️  — informação geral (início de fase, contadores)
"cota"      # 🔢 — atualização de cota de requisições
```

### Fluxo completo do orchestrator

```
INÍCIO
  │
  ├─ callback_log("Iniciando coleta — {liga} {temporada}", "info")
  ├─ Carregar checkpoint do Supabase
  ├─ Verificar cota: se cota_disponivel() == False → logar e encerrar
  │
  ├─ FASE 0 — Reprocessar agendados
  │   Se deve_reprocessar_agendados(checkpoint):
  │     Buscar todos api_fixture_id com status "agendado" no banco
  │     Para cada fixture agendado:
  │       Verificar se stop_flag() → encerrar se True
  │       Verificar cota → encerrar se esgotada
  │       Chamar get_fixtures_by_date para a data daquele fixture
  │       Se retornar status "finalizado": atualizar no banco + coletar stats + lineup
  │       callback_log(resultado, tipo)
  │
  ├─ FASE 1 — Intervalo descoberto (jogos novos/perdidos)
  │   intervalo = calcular_intervalo_descoberto(checkpoint, agora)
  │   Se intervalo não é None:
  │     datas = gerar_datas_intervalo(intervalo[0], intervalo[1])
  │     Para cada data em datas:
  │       Verificar stop_flag() e cota
  │       Coletar fixtures do dia → upsert no banco
  │       Para cada fixture finalizado e sem statistics: coletar stats
  │       Para cada fixture finalizado e sem lineup: coletar lineup
  │       callback_log e callback_stats a cada item
  │
  ├─ FASE 2 — Coleta retroativa (histórico)
  │   datas = gerar_datas_retroativas(checkpoint["data_mais_antiga"])
  │   Para cada data em datas:
  │     Verificar stop_flag() → encerrar se True
  │     Verificar cota → encerrar se esgotada
  │     Coletar fixtures do dia → upsert no banco
  │     Para cada fixture finalizado: coletar stats e lineup se ausentes
  │     callback_log e callback_stats a cada item
  │
  ├─ FASE 3 — Standings
  │   Se cota_disponivel():
  │     Coletar standings da liga/temporada
  │     Upsert no banco
  │     callback_log("Classificação atualizada", "sucesso")
  │
  ├─ Atualizar checkpoint no Supabase
  │   data_mais_recente = get_data_mais_recente(liga_id, temporada)
  │   data_mais_antiga  = get_data_mais_antiga(liga_id, temporada)
  │   upsert_checkpoint(...)
  │
  └─ Retornar resumo:
     {
       "fixtures_novos": int,
       "fixtures_atualizados": int,
       "statistics_coletadas": int,
       "lineups_coletadas": int,
       "standings_atualizados": bool,
       "requisicoes_usadas": int,
       "cota_restante": int,
       "encerrado_por": str,  # "cota_esgotada" | "usuario_cancelou" | "concluido"
     }
```

### Regras do orchestrator

- Nunca fazer mais de uma requisição por segundo (respeitar API_FOOTBALL_RATE_SLEEP)
- Sempre verificar `stop_flag()` antes de cada requisição
- Sempre verificar `cota_disponivel()` antes de cada requisição
- Se um upsert retornar False (já existia): não logar como sucesso, apenas ignorar
- Só coletar statistics e lineups de fixtures com status "finalizado"
- Fixtures com status "adiado" ou "cancelado": upsert mas não coletar stats/lineup

---

## Módulo: ui/worker.py

### Responsabilidade
Executar a coleta em QThread separada para não travar a interface.

### Implementação

```python
from PyQt6.QtCore import QThread, pyqtSignal

class ColetaWorker(QThread):
    # Sinais emitidos para a UI
    log_emitido = pyqtSignal(str, str)       # (mensagem, tipo)
    stats_atualizadas = pyqtSignal(dict)     # dict com contadores da sessão
    progresso_atualizado = pyqtSignal(int, int)  # (atual, total)
    coleta_finalizada = pyqtSignal(dict)     # resumo final

    def __init__(self, liga_id: int, temporada: int,
                 db: SupabaseClient, api: ApiFootballClient):
        ...

    def run(self):
        # Chama orchestrator.executar_coleta com os callbacks mapeados para os sinais
        # stop_flag mapeado para self._stop (bool controlado por self.cancelar())

    def cancelar(self):
        # Define self._stop = True
```

---

## Módulo: ui/widgets/log_panel.py

### Responsabilidade
Componente reutilizável de log em tempo real. Instanciado duas vezes na UI — uma para
API-Football e outra para FBref. Cada instância é completamente independente.

### Implementação

```python
class LogPanel(QWidget):
    # Construtor recebe título (str) exibido como cabeçalho do painel
    # Exemplo: LogPanel("API-Football") e LogPanel("FBref")
    def __init__(self, titulo: str, parent=None):
        ...

    # QGroupBox com o título recebido envolvendo o QTextEdit
    # QTextEdit somente leitura com scroll automático para o final
    # Botão [🗑️ Limpar] no canto superior direito do cabeçalho do GroupBox
    # Fundo escuro, fonte monoespaçada (Courier New ou Consolas), 12px
    #
    # Formatação por tipo:
    #   "sucesso" → texto verde   #2ecc71, prefixo "✅ "
    #   "aviso"   → texto amarelo #f39c12, prefixo "⚠️  "
    #   "erro"    → texto vermelho #e74c3c, prefixo "❌ "
    #   "info"    → texto branco  #eaeaea, prefixo "ℹ️  "
    #   "cota"    → texto azul    #3498db, prefixo "🔢 "
    #
    # Cada linha começa com timestamp: "[HH:MM:SS] "
    # Quando atingir LOG_MAX_LINES: limpar e adicionar "--- log limpo ---"

    def adicionar_log(self, mensagem: str, tipo: str) -> None
    # Adiciona linha formatada e rola para o final

    def limpar(self) -> None
    # Limpa todo o conteúdo do log
```

---

## Módulo: ui/widgets/stats_panel.py

### Responsabilidade
Painel lateral com contadores em tempo real da sessão atual.

### Campos a exibir (QLabel para cada valor)

```
Requisições usadas hoje:   [valor] / 95
Cota restante:             [valor]
─────────────────────────────────────
Fixtures novos:            [valor]
Fixtures atualizados:      [valor]
Estatísticas coletadas:    [valor]
Escalações coletadas:      [valor]
Standings atualizados:     [Sim | —]
─────────────────────────────────────
Fase atual:                [texto]
Última data coletada:      [DD/MM/YYYY]
```

### Implementação

```python
class StatsPanel(QWidget):

    def atualizar(self, stats: dict) -> None
    # Atualiza todos os campos com os valores do dict
    # dict esperado:
    # {
    #   "requisicoes_hoje": int,
    #   "cota_restante": int,
    #   "fixtures_novos": int,
    #   "fixtures_atualizados": int,
    #   "statistics_coletadas": int,
    #   "lineups_coletadas": int,
    #   "standings_atualizados": bool,
    #   "fase_atual": str,
    #   "ultima_data": str,
    # }
```

---

## Módulo: ui/app.py

### Responsabilidade
Janela principal da aplicação.

### Especificação visual

```
Janela: 1300 × 750px, não redimensionável
Tema: escuro
  fundo principal:  #1a1a2e
  fundo painel:     #16213e
  destaque:         #e94560
  texto:            #eaeaea
  borda:            #0f3460
Fonte padrão: Segoe UI ou Inter, 13px
```

### Layout da janela

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  ⚽ Coletor de Dados — Futebol                                               │
├──────────────────────┬───────────────────────────┬───────────────────────────┤
│  CONFIGURAÇÃO        │  API-FOOTBALL             │  FBREF                    │
│                      │                           │                           │
│  Liga:               │  Liga:                    │  Liga:                    │
│  [Brasileirão S.A ▾] │  [Brasileirão S.A    ▾]  │  [Brasileirão S.A    ▾]  │
│                      │                           │                           │
│  Temporada:          │  Temporada:               │  Temporada:               │
│  [2024          ▾]   │  [2024              ▾]    │  [2024              ▾]    │
│                      │                           │                           │
│  ──────────────────  │  Limite de req.:          │                           │
│                      │  [95        ] / dia       │                           │
│  Cota hoje:          │                           │                           │
│  [23 / 95]           │  [▶ Iniciar Coleta API]   │  [🔄 Coletar FBref]      │
│                      │  [⏹ Cancelar API    ](*)  │  [⏹ Cancelar FBref ](*)  │
│                      │                           │                           │
│                      │  (*) só durante coleta    │  (*) só durante coleta    │
├──────────────────────┴───────────────────────────┴───────────────────────────┤
│  ┌─── API-Football ──────────────────────┐  ┌─── FBref ─────────────────┐   │
│  │                                       │  │                           │   │
│  │  [LogPanel("API-Football")]           │  │  [LogPanel("FBref")]      │   │
│  │                              [🗑️]    │  │                   [🗑️]   │   │
│  └───────────────────────────────────────┘  └───────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────┘
```

**Dimensões:** 1300 × 750px, não redimensionável.
Os dois LogPanels ocupam metade da largura cada, altura igual, lado a lado.
Cada LogPanel recebe o título correspondente via construtor.
Os controles de Liga e Temporada dos painéis API-Football e FBref são independentes
— o usuário pode coletar ligas/temporadas diferentes em cada fonte.
O painel "CONFIGURAÇÃO" à esquerda exibe apenas o contador de cota do dia (lido do Supabase).

### Comportamento dos botões

**[▶ Iniciar Coleta API]**
- Lê liga_id e temporada do painel API-Football
- Atualiza API_FOOTBALL_SAFE_LIMIT com o valor do campo limite em runtime
- Instancia `ColetaWorker` e conecta `log_emitido` ao `LogPanel("API-Football")`
- Conecta `stats_atualizadas` ao `StatsPanel` (exibido no painel CONFIGURAÇÃO)
- Desabilita campos do painel API-Football e o botão Iniciar
- Habilita `[⏹ Cancelar API]`
- Inicia o worker

**[⏹ Cancelar API]**
- Chama `worker_api.cancelar()`
- Adiciona ao LogPanel API-Football: "ℹ️ Cancelamento solicitado — aguardando requisição atual..."
- Desabilitado quando não há coleta API ativa

**[🔄 Coletar FBref]**
- Lê liga_id e temporada do painel FBref (independente do painel API-Football)
- Abre QDialog de confirmação: "A coleta do FBref pode demorar vários minutos devido ao rate limit de scraping. Continuar?"
- Se confirmado: instancia `ColetaFBrefWorker`
- Conecta `log_emitido` ao `LogPanel("FBref")` — não ao log da API-Football
- Habilita `[⏹ Cancelar FBref]`
- Disponível mesmo durante coleta da API-Football ativa

**[⏹ Cancelar FBref]**
- Chama `worker_fbref.cancelar()`
- Adiciona ao LogPanel FBref: "ℹ️ Cancelamento solicitado..."
- Desabilitado quando não há coleta FBref ativa

**Ao finalizar ColetaWorker (sinal `coleta_finalizada`):**
- Habilita campos e botão `[▶ Iniciar Coleta API]`
- Desabilita `[⏹ Cancelar API]`
- Adiciona ao LogPanel API-Football o resumo final com todos os contadores
- Exibe QMessageBox com resumo se `encerrado_por == "concluido"`

**Ao finalizar ColetaFBrefWorker (sinal `coleta_finalizada`):**
- Habilita `[🔄 Coletar FBref]`
- Desabilita `[⏹ Cancelar FBref]`
- Adiciona ao LogPanel FBref: "✅ Coleta FBref concluída — {total} times inseridos/atualizados"

### ColetaFBrefWorker (definir em ui/worker.py junto ao ColetaWorker)

```python
class ColetaFBrefWorker(QThread):
    log_emitido = pyqtSignal(str, str)   # conectado ao LogPanel("FBref")
    coleta_finalizada = pyqtSignal(int)  # total de times inseridos

    def __init__(self, liga_id: int, temporada: int,
                 db: SupabaseClient, fbref: FBrefClient):
        ...

    def run(self):
        # Chama fbref.get_xg_temporada com callback_log mapeado para log_emitido
        # Para cada item retornado: db.upsert_fbref_xg
        # Emite log_emitido a cada time processado
        # Emite coleta_finalizada com total inserido ao terminar

    def cancelar(self):
        # Define self._stop = True
        # O fbref.get_xg_temporada deve verificar o stop_flag entre cada time
```

---

## Módulo: main.py

```python
import sys
from PyQt6.QtWidgets import QApplication
from ui.app import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Coletor de Dados — Futebol")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

---

## Observações Finais para o Agente de Código

- Nunca usar `print()` — usar `logging` com nível INFO
- `liga_id` e `temporada` são colunas — nunca criar tabela por liga ou por temporada
- A reconciliação entre fontes acontece em `dim_time_alias`, nunca dentro das tabelas `raw_*`
- Nomes de time vindos do FBref sem alias cadastrado geram aviso no log; jamais casar
  por similaridade — junção errada silenciosa é pior que junção ausente
- Todo acesso ao Supabase passa exclusivamente por `SupabaseClient`
- Todo acesso à API-Football passa exclusivamente por `ApiFootballClient`
- Timeout de 10 segundos em todas as chamadas HTTP
- O campo `limite de req.` na UI deve sobrescrever `API_FOOTBALL_SAFE_LIMIT` em runtime (não no .env)
- Gerar `schema.sql` separado com todo o DDL para execução manual no Supabase
- O Supabase é compartilhado entre dois desenvolvedores — nunca assumir banco vazio; sempre usar upsert com on_conflict
- Fixtures com status "adiado" devem ser reprocessados na Fase 0 das próximas coletas (tratá-los como "agendado" para fins de reprocessamento)
- `LogPanel` é um componente reutilizável — instanciar duas vezes em `ui/app.py`:
  `self.log_api = LogPanel("API-Football")` e `self.log_fbref = LogPanel("FBref")`
- Os sinais de `ColetaWorker` conectam ao `self.log_api`
- Os sinais de `ColetaFBrefWorker` conectam ao `self.log_fbref`
- Os dois workers podem rodar simultaneamente — cada um em sua própria QThread, sem compartilhar estado
- Os seletores de Liga e Temporada dos painéis API-Football e FBref são widgets independentes — não sincronizar entre si
