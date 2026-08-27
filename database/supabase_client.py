"""Cliente Supabase — única interface com o banco de dados.

Nenhum outro módulo importa o SDK do Supabase diretamente. Todo acesso ao banco
passa por esta classe.

O banco é compartilhado entre dois desenvolvedores: nunca assumir banco vazio.
Toda escrita usa upsert com on_conflict explícito.

Erros do SDK propagam para o chamador — a camada de banco não os silencia. Quem
precisa continuar apesar da falha (o orchestrator) decide o que fazer.
"""

import logging
from datetime import date, datetime, timezone

from supabase import Client, create_client

import config

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Interface única com o Supabase."""

    def __init__(self, url: str | None = None, key: str | None = None):
        url = url or config.SUPABASE_URL
        key = key or config.SUPABASE_KEY
        if not url or not key:
            raise RuntimeError(
                "SUPABASE_URL e SUPABASE_KEY precisam estar definidos no .env. "
                "Copie o .env.example para .env e preencha com suas chaves."
            )
        self.client: Client = create_client(url, key)
        logger.info("Cliente Supabase inicializado")

    # ------------------------------------------------------------------ #
    # Helpers internos
    # ------------------------------------------------------------------ #

    @staticmethod
    def _hoje() -> str:
        """Data de hoje em formato ISO (YYYY-MM-DD), para a coluna DATE da cota."""
        return date.today().isoformat()

    @staticmethod
    def _agora() -> str:
        """Timestamp atual em UTC, formato ISO, para colunas TIMESTAMPTZ."""
        return datetime.now(timezone.utc).isoformat()

    # ------------------------------------------------------------------ #
    # Checkpoint
    # ------------------------------------------------------------------ #

    def get_checkpoint(self, liga_id: int, temporada: int) -> dict | None:
        """Retorna a linha de coleta_checkpoint da liga/temporada, ou None."""
        resp = (
            self.client.table("coleta_checkpoint")
            .select("*")
            .eq("liga_id", liga_id)
            .eq("temporada", temporada)
            .limit(1)
            .execute()
        )
        return resp.data[0] if resp.data else None

    def upsert_checkpoint(
        self,
        liga_id: int,
        temporada: int,
        data_mais_recente: str | None,
        data_mais_antiga: str | None,
    ) -> None:
        """Grava o checkpoint da liga/temporada, marcando ultima_coleta_em como agora."""
        payload = {
            "liga_id": liga_id,
            "temporada": temporada,
            "data_mais_recente": data_mais_recente,
            "data_mais_antiga": data_mais_antiga,
            "ultima_coleta_em": self._agora(),
        }
        self.client.table("coleta_checkpoint").upsert(
            payload, on_conflict="liga_id,temporada"
        ).execute()
        logger.info(
            "Checkpoint atualizado: liga=%s temporada=%s recente=%s antiga=%s",
            liga_id,
            temporada,
            data_mais_recente,
            data_mais_antiga,
        )

    # ------------------------------------------------------------------ #
    # Cota diária
    # ------------------------------------------------------------------ #

    def get_cota_hoje(self) -> int:
        """Requisições já usadas hoje pela origem configurada.

        Retorna 0 se ainda não há linha para o dia. A cota é contabilizada por
        (data, origem): com chave compartilhada entre os dois desenvolvedores todos
        usam a mesma origem e o contador é global; com uma chave por dev, cada um
        define COLETA_ORIGEM no seu .env e tem o seu próprio contador.
        """
        resp = (
            self.client.table("coleta_cota_diaria")
            .select("requisicoes_usadas")
            .eq("data", self._hoje())
            .eq("origem", config.COLETA_ORIGEM)
            .limit(1)
            .execute()
        )
        if not resp.data:
            return 0
        return resp.data[0]["requisicoes_usadas"] or 0

    def incrementar_cota(self, quantidade: int = 1) -> int:
        """Soma `quantidade` à cota de hoje da origem configurada e retorna o novo total.

        Faz leitura seguida de escrita: com dois desenvolvedores coletando ao
        mesmo tempo sobre a MESMA origem, incrementos simultâneos podem se perder.
        A reserva de segurança (API_FOOTBALL_SAFE_LIMIT = 95 de 100) absorve esse
        desvio. Com uma origem por dev, a disputa deixa de existir.
        """
        novo_total = self.get_cota_hoje() + quantidade
        payload = {
            "data": self._hoje(),
            "origem": config.COLETA_ORIGEM,
            "requisicoes_usadas": novo_total,
            "atualizado_em": self._agora(),
        }
        self.client.table("coleta_cota_diaria").upsert(
            payload, on_conflict="data,origem"
        ).execute()
        return novo_total

    # ------------------------------------------------------------------ #
    # Dimensão de times — ponte entre as fontes
    # ------------------------------------------------------------------ #

    def upsert_time(self, time_api_id: int, nome: str) -> None:
        """Registra o time canônico e o alias da própria API-Football.

        Chamado ao gravar fixtures, onde id e nome vêm juntos de graça. É o que
        popula dim_time sem nenhuma requisição extra à API.
        """
        self.client.table("dim_time").upsert(
            {
                "time_api_id": time_api_id,
                "nome_canonico": nome,
                "atualizado_em": self._agora(),
            },
            on_conflict="time_api_id",
        ).execute()
        self.upsert_time_alias(time_api_id, "api_football", nome)

    def upsert_time_alias(self, time_api_id: int, fonte: str, alias: str) -> None:
        """Associa um nome de uma fonte ao time canônico.

        O par (fonte, alias) é único: um mesmo nome numa fonte nunca aponta para
        dois times diferentes.
        """
        self.client.table("dim_time_alias").upsert(
            {"time_api_id": time_api_id, "fonte": fonte, "alias": alias},
            on_conflict="fonte,alias",
        ).execute()

    def get_time_api_id_por_alias(self, fonte: str, alias: str) -> int | None:
        """Resolve o nome de uma fonte para o time_api_id canônico.

        Retorna None se o alias ainda não foi mapeado — é o caso esperado para
        times novos do FBref, e o coletor deve logar aviso em vez de adivinhar.
        """
        resp = (
            self.client.table("dim_time_alias")
            .select("time_api_id")
            .eq("fonte", fonte)
            .eq("alias", alias)
            .limit(1)
            .execute()
        )
        return resp.data[0]["time_api_id"] if resp.data else None

    # ------------------------------------------------------------------ #
    # Fixtures
    # ------------------------------------------------------------------ #

    def upsert_fixture(self, fixture: dict) -> bool:
        """Insere o fixture. True se era novo, False se já existia (não altera)."""
        resp = (
            self.client.table("raw_api_football_fixtures")
            .upsert(fixture, on_conflict="api_fixture_id", ignore_duplicates=True)
            .execute()
        )
        return bool(resp.data)

    def get_fixture_ids_by_status(
        self, status: str, liga_id: int, temporada: int
    ) -> list[int]:
        """IDs dos fixtures da liga/temporada com o status informado."""
        resp = (
            self.client.table("raw_api_football_fixtures")
            .select("api_fixture_id")
            .eq("status", status)
            .eq("liga_id", liga_id)
            .eq("temporada", temporada)
            .execute()
        )
        return [linha["api_fixture_id"] for linha in resp.data]

    def update_fixture_status(
        self, api_fixture_id: int, status: str, gols_casa: int, gols_fora: int
    ) -> None:
        """Atualiza status e placar de um fixture já gravado."""
        self.client.table("raw_api_football_fixtures").update(
            {"status": status, "gols_casa": gols_casa, "gols_fora": gols_fora}
        ).eq("api_fixture_id", api_fixture_id).execute()

    def get_data_mais_recente(self, liga_id: int, temporada: int) -> str | None:
        """Maior data_jogo da liga/temporada, em ISO. None se não há fixtures."""
        return self._extremo_data_jogo(liga_id, temporada, desc=True)

    def get_data_mais_antiga(self, liga_id: int, temporada: int) -> str | None:
        """Menor data_jogo da liga/temporada, em ISO. None se não há fixtures."""
        return self._extremo_data_jogo(liga_id, temporada, desc=False)

    def _extremo_data_jogo(
        self, liga_id: int, temporada: int, desc: bool
    ) -> str | None:
        resp = (
            self.client.table("raw_api_football_fixtures")
            .select("data_jogo")
            .eq("liga_id", liga_id)
            .eq("temporada", temporada)
            .order("data_jogo", desc=desc)
            .limit(1)
            .execute()
        )
        return resp.data[0]["data_jogo"] if resp.data else None

    # ------------------------------------------------------------------ #
    # Statistics
    # ------------------------------------------------------------------ #

    def upsert_statistics(self, stats: dict) -> bool:
        """Insere estatísticas de um time num jogo. True se era novo."""
        resp = (
            self.client.table("raw_api_football_statistics")
            .upsert(
                stats,
                on_conflict="api_fixture_id,time_api_id",
                ignore_duplicates=True,
            )
            .execute()
        )
        return bool(resp.data)

    def fixture_tem_statistics(self, api_fixture_id: int) -> bool:
        """True se já existem estatísticas gravadas para o fixture."""
        resp = (
            self.client.table("raw_api_football_statistics")
            .select("id")
            .eq("api_fixture_id", api_fixture_id)
            .limit(1)
            .execute()
        )
        return bool(resp.data)

    # ------------------------------------------------------------------ #
    # Lineups
    # ------------------------------------------------------------------ #

    def upsert_lineup(self, lineup: dict) -> bool:
        """Insere a escalação de um time num jogo. True se era nova."""
        resp = (
            self.client.table("raw_api_football_lineups")
            .upsert(
                lineup,
                on_conflict="api_fixture_id,time_api_id",
                ignore_duplicates=True,
            )
            .execute()
        )
        return bool(resp.data)

    def fixture_tem_lineup(self, api_fixture_id: int) -> bool:
        """True se já existe escalação gravada para o fixture."""
        resp = (
            self.client.table("raw_api_football_lineups")
            .select("id")
            .eq("api_fixture_id", api_fixture_id)
            .limit(1)
            .execute()
        )
        return bool(resp.data)

    # ------------------------------------------------------------------ #
    # Standings
    # ------------------------------------------------------------------ #

    def upsert_standings(self, standings: list[dict]) -> int:
        """Grava a classificação inteira de uma vez. Retorna registros afetados."""
        if not standings:
            return 0
        resp = (
            self.client.table("raw_api_football_standings")
            .upsert(standings, on_conflict="liga_id,temporada,time_api_id")
            .execute()
        )
        return len(resp.data)

    # ------------------------------------------------------------------ #
    # FBref
    # ------------------------------------------------------------------ #

    def upsert_fbref_xg(self, xg_data: dict) -> bool:
        """Grava xG/xGA de um time numa temporada, sobrescrevendo o que existir.

        Retorna True se o registro era novo, False se já existia e foi atualizado.
        Diferente das demais tabelas, aqui o conflito resolve por UPDATE: os números
        do FBref mudam conforme a temporada avança. Por isso a existência é
        consultada antes — o upsert sozinho não distingue insert de update.
        """
        existentes = (
            self.client.table("raw_fbref_xg")
            .select("id")
            .eq("liga_id", xg_data["liga_id"])
            .eq("temporada", xg_data["temporada"])
            .eq("time_nome", xg_data["time_nome"])
            .limit(1)
            .execute()
        )
        era_novo = not existentes.data

        self.client.table("raw_fbref_xg").upsert(
            xg_data, on_conflict="liga_id,temporada,time_nome"
        ).execute()
        return era_novo

    def get_fbref_xg(self, liga_id: int, temporada: int) -> list[dict]:
        """Todos os registros de xG da liga/temporada."""
        resp = (
            self.client.table("raw_fbref_xg")
            .select("*")
            .eq("liga_id", liga_id)
            .eq("temporada", temporada)
            .execute()
        )
        return resp.data
