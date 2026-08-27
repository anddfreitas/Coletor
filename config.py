"""Configurações e constantes globais do coletor.

Carrega as variáveis de ambiente do .env e define as constantes usadas por todos
os módulos.

IMPORTANTE — API_FOOTBALL_SAFE_LIMIT é sobrescrito em runtime pela UI (campo
"Limite de req."). Os demais módulos devem lê-lo sempre como atributo do módulo
(``import config`` + ``config.API_FOOTBALL_SAFE_LIMIT``) e nunca com
``from config import API_FOOTBALL_SAFE_LIMIT``, que congelaria o valor no import.
"""

import logging
import os

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# Credenciais (.env — nunca commitado)
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
API_FOOTBALL_KEY = os.getenv("API_FOOTBALL_KEY")

# Identifica de quem é a cota diária na tabela coleta_cota_diaria.
# O banco é compartilhado entre dois desenvolvedores. Com uma chave da
# API-Football compartilhada, os dois deixam o default e o contador é global.
# Com uma chave por dev, cada um põe um valor próprio no seu .env (ex.: "anderson")
# e passa a ter as suas 100 req/dia contabilizadas em separado.
COLETA_ORIGEM = os.getenv("COLETA_ORIGEM", "compartilhada")

# API
API_FOOTBALL_BASE_URL = "https://v3.football.api-sports.io"
API_FOOTBALL_DAILY_LIMIT = 100
API_FOOTBALL_SAFE_LIMIT = 95      # Para quando a coleta deve parar (reserva de segurança)
API_FOOTBALL_RATE_SLEEP = 0.5     # Segundos entre requisições
API_FOOTBALL_TIMEOUT = 10         # Timeout de todas as chamadas HTTP, em segundos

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
# ATENÇÃO: soccerdata 1.9.1 só conhece as 5 grandes ligas europeias e torneios
# internacionais. "BRA-Serie A" e "BRA-Serie B" exigem configuração de liga
# customizada (league_dict.json) — ver pendência 3 no CLAUDE.md.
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
