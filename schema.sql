-- Coletor de Dados — Futebol
-- Execute este arquivo no SQL Editor do Supabase antes de rodar o coletor.
-- Painel Supabase → SQL Editor → cole este conteúdo → Run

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
CREATE TABLE IF NOT EXISTS coleta_cota_diaria (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  data DATE NOT NULL UNIQUE,         -- dia da cota (DATE, não TIMESTAMP)
  requisicoes_usadas INT DEFAULT 0,
  atualizado_em TIMESTAMPTZ DEFAULT NOW()
);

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

-- Dados brutos do FBref (xG agregado por time/temporada)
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
