-- Coletor de Dados — Futebol
-- Execute este arquivo no SQL Editor do Supabase antes de rodar o coletor.
-- Painel Supabase → SQL Editor → cole este conteúdo → Run
--
-- Modelagem (schema v2):
--   liga_id é COLUNA, nunca nome de tabela. Uma tabela por liga custaria 40 tabelas
--   e UNION de 10 para qualquer consulta cross-liga, sem ganho: o volume total
--   (~19k fixtures) é resolvido por índice.
--   Uma tabela por FONTE, não por liga: as tabelas raw_* são fiéis ao que cada API
--   devolveu, sem reconciliação na ingestão. A ponte entre as fontes vive em
--   dim_time_alias e nas views do final deste arquivo.

-- =====================================================================
-- Controle de coleta
-- =====================================================================

-- Checkpoint de coleta (uma linha por liga+temporada)
CREATE TABLE IF NOT EXISTS coleta_checkpoint (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  liga_id INT NOT NULL,
  temporada INT NOT NULL,
  data_mais_recente TIMESTAMPTZ,     -- timestamp do jogo mais recente no banco
  data_mais_antiga TIMESTAMPTZ,      -- até onde já foi retroativamente
  ultima_coleta_em TIMESTAMPTZ,      -- quando foi executada a última coleta
  UNIQUE(liga_id, temporada)
);

-- Controle de cota diária da API-Football
-- 'origem' identifica de quem é a cota. Com uma chave compartilhada entre os dois
-- desenvolvedores, todos usam o default e o contador é global (comportamento
-- original). Com uma chave por dev, cada um define COLETA_ORIGEM no seu .env e
-- passa a ter as suas próprias 100 req/dia contabilizadas em separado.
CREATE TABLE IF NOT EXISTS coleta_cota_diaria (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  data DATE NOT NULL,                -- dia da cota (DATE, não TIMESTAMP)
  origem TEXT NOT NULL DEFAULT 'compartilhada',
  requisicoes_usadas INT DEFAULT 0,
  atualizado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(data, origem)
);

-- =====================================================================
-- Dimensão de times — ponte entre as fontes
-- =====================================================================

-- Time canônico. O time_api_id da API-Football é a chave do sistema.
CREATE TABLE IF NOT EXISTS dim_time (
  time_api_id INT PRIMARY KEY,
  nome_canonico TEXT NOT NULL,
  atualizado_em TIMESTAMPTZ DEFAULT NOW()
);

-- Como cada fonte escreve o nome desse time.
-- UNIQUE(fonte, alias) garante que um nome de uma fonte nunca aponte para dois times.
CREATE TABLE IF NOT EXISTS dim_time_alias (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  time_api_id INT NOT NULL REFERENCES dim_time(time_api_id) ON DELETE CASCADE,
  fonte TEXT NOT NULL,               -- 'api_football' | 'fbref' | futuras fontes
  alias TEXT NOT NULL,               -- nome exatamente como a fonte escreve
  criado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(fonte, alias)
);

-- =====================================================================
-- Camada raw — API-Football
-- =====================================================================

-- Dados brutos da API-Football
CREATE TABLE IF NOT EXISTS raw_api_football_fixtures (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  api_fixture_id INT NOT NULL UNIQUE,
  liga_id INT NOT NULL,
  temporada INT NOT NULL,
  rodada TEXT,
  data_jogo TIMESTAMPTZ NOT NULL,
  status TEXT NOT NULL,              -- 'finalizado' | 'agendado' | 'adiado' | 'cancelado'
  time_casa_api_id INT NOT NULL,
  time_casa_nome TEXT NOT NULL,
  time_fora_api_id INT NOT NULL,
  time_fora_nome TEXT NOT NULL,
  gols_casa INT,                     -- NULL se não finalizado
  gols_fora INT,                     -- NULL se não finalizado
  coletado_em TIMESTAMPTZ DEFAULT NOW()
);

-- Estatísticas por jogo (API-Football)
CREATE TABLE IF NOT EXISTS raw_api_football_statistics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  api_fixture_id INT NOT NULL,
  time_api_id INT NOT NULL,
  posse_bola FLOAT,
  finalizacoes INT,
  finalizacoes_no_gol INT,
  escanteios INT,
  faltas INT,
  cartoes_amarelos INT,
  cartoes_vermelhos INT,
  passes_totais INT,
  precisao_passes FLOAT,
  xg FLOAT,                          -- NULL se não disponível no plano free
  coletado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(api_fixture_id, time_api_id)
);

-- Escalações por jogo (API-Football)
CREATE TABLE IF NOT EXISTS raw_api_football_lineups (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  api_fixture_id INT NOT NULL,
  time_api_id INT NOT NULL,
  time_nome TEXT,
  tecnico TEXT,
  formacao TEXT,
  titulares JSONB NOT NULL,          -- lista de {api_id, nome, posicao, numero}
  reservas JSONB,                    -- lista de {api_id, nome, posicao, numero}
  coletado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(api_fixture_id, time_api_id)
);

-- Classificação por liga/temporada (API-Football)
CREATE TABLE IF NOT EXISTS raw_api_football_standings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  liga_id INT NOT NULL,
  temporada INT NOT NULL,
  time_api_id INT NOT NULL,
  time_nome TEXT NOT NULL,
  posicao INT,
  pontos INT,
  jogos INT,
  vitorias INT,
  empates INT,
  derrotas INT,
  gols_marcados INT,
  gols_sofridos INT,
  saldo_gols INT,
  coletado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(liga_id, temporada, time_api_id)
);

-- =====================================================================
-- Camada raw — FBref
-- =====================================================================

-- Dados brutos do FBref (xG agregado por time/temporada)
-- Guarda o nome exatamente como o FBref escreve. A ligação com o time_api_id
-- NÃO é feita aqui: é resolvida por dim_time_alias na view vw_fbref_xg_conciliado.
CREATE TABLE IF NOT EXISTS raw_fbref_xg (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  liga_id INT NOT NULL,              -- liga_id correspondente ao mapa FBREF_LIGA_MAP
  temporada INT NOT NULL,
  time_nome TEXT NOT NULL,
  xg_total FLOAT,
  xga_total FLOAT,
  xg_media_por_jogo FLOAT,
  xga_media_por_jogo FLOAT,
  jogos INT,
  coletado_em TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(liga_id, temporada, time_nome)
);

-- =====================================================================
-- Índices
-- =====================================================================
-- As constraints UNIQUE acima já criam índice implícito e cobrem a maioria das
-- consultas do SupabaseClient. Só estes dois caminhos ficavam descobertos:

-- get_data_mais_recente / get_data_mais_antiga
CREATE INDEX IF NOT EXISTS idx_fixtures_liga_temporada_data
  ON raw_api_football_fixtures (liga_id, temporada, data_jogo);

-- get_fixture_ids_by_status (Fase 0 do orchestrator)
CREATE INDEX IF NOT EXISTS idx_fixtures_status
  ON raw_api_football_fixtures (status, liga_id, temporada);

-- =====================================================================
-- Views de conciliação
-- =====================================================================

-- xG do FBref já resolvido para o id canônico.
-- time_api_id vem NULL enquanto o alias não estiver cadastrado.
CREATE OR REPLACE VIEW vw_fbref_xg_conciliado AS
SELECT x.*, a.time_api_id
FROM raw_fbref_xg x
LEFT JOIN dim_time_alias a ON a.fonte = 'fbref' AND a.alias = x.time_nome;

-- O que ainda falta mapear. Alimenta o preenchimento manual de dim_time_alias.
CREATE OR REPLACE VIEW vw_fbref_times_sem_mapeamento AS
SELECT DISTINCT x.liga_id, x.temporada, x.time_nome
FROM raw_fbref_xg x
LEFT JOIN dim_time_alias a ON a.fonte = 'fbref' AND a.alias = x.time_nome
WHERE a.time_api_id IS NULL;
