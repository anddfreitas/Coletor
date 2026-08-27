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
Exceção: schema.sql está completo (7 tabelas) e pronto para execução no Supabase.

## Ambiente local
venv/ criado com Python 3.14.6 e requirements.txt instalado (tudo em wheel).
Verificado: supabase 2.7.4, httpx 0.27.2, pandas 2.3.3, soccerdata 1.9.1, PyQt6 6.7.1 e
python-dotenv 1.0.1 importam; QApplication instancia (testada offscreen).
Interpretador: venv/Scripts/python.exe

## Próximo passo
Após o commit do Estágio 0 e criação da branch feature/implementacao:
Iniciar Estágio 1 — implementar config.py e database/supabase_client.py

## Decisões tomadas
- Ambiente local roda Python 3.14.6 (único instalado); pins de pandas e soccerdata
  ajustados para versões com wheel cp314 em vez de instalar um Python 3.11/3.12
- Raiz do projeto é a pasta v1/ (não uma subpasta coletor/) — spec atualizada de acordo
- Janela da UI: 1300 × 750px (a spec tinha 1100 × 680 e 1300 × 750 em pontos diferentes;
  adotado 1300 × 750, que é o que comporta o layout de 3 colunas + 2 LogPanels lado a lado)
- LogPanel é componente reutilizável instanciado duas vezes (API-Football e FBref)
- Dois workers independentes: ColetaWorker e ColetaFBrefWorker
- Coleta por intervalo de datas com checkpoint persistido no Supabase
- Cota diária da API-Football controlada via tabela coleta_cota_diaria no Supabase
- FBref acionado por botão separado, log separado, worker separado

## Pendências e observações
Pontos abertos identificados na leitura da spec — resolver no estágio indicado:

1. [Estágio 3] Fase 0 do orchestrator gasta 1 requisição por fixture agendado.
   Com 95 req/dia e uma rodada de 10 jogos, são 10 requisições para o que caberia em 1
   (a API retorna todos os jogos de uma data). Avaliar agrupar os agendados por data.
   Além disso, get_fixture_ids_by_status() retorna só IDs — a Fase 0 precisa também da
   data_jogo de cada fixture, que nenhum contrato do SupabaseClient fornece hoje.

2. [Estágio 3] deve_reprocessar_agendados(checkpoint) tem descrição incompatível com a
   assinatura: o comentário diz "retorna True se existem fixtures agendados no banco",
   mas a função só recebe o checkpoint, sem acesso ao banco. Adotar a regra concreta
   ("última coleta há mais de 3 horas") e definir o retorno quando checkpoint is None.

3. [Estágio 2 — BLOQUEADOR] soccerdata 1.9.1 não conhece as ligas brasileiras.
   FBref.available_leagues() retorna apenas 9: Big 5 European Leagues Combined,
   ENG-Premier League, ESP-La Liga, FRA-Ligue 1, GER-Bundesliga, ITA-Serie A,
   INT-European Championship, INT-World Cup, INT-Women's World Cup.
   "BRA-Serie A" e "BRA-Serie B" — as duas primeiras ligas de LIGAS em config.py e o
   alvo principal do projeto — NÃO estão na lista. Sem tratamento, get_xg_temporada()
   cai sempre no ramo "Liga não mapeada no FBref" para o Brasileirão.
   Saída conhecida: soccerdata aceita ligas customizadas via
   ~/soccerdata/config/league_dict.json (mapeando o nome para o comp id do FBref).
   Atenção: esse arquivo fica FORA do repositório, no home do usuário — com dois
   desenvolvedores, ou versíona-se um league_dict.json no repo apontado por
   SOCCERDATA_DIR, ou cada um configura o seu na mão. Decidir no Estágio 2.

4. [Estágio 2] xGA — caminho encontrado, falta validar com rede.
   A assinatura real é read_team_season_stats(stat_type="standard",
   opponent_stats=False). Com opponent_stats=True vêm as estatísticas concedidas,
   que é de onde sai o xGA exigido por raw_fbref_xg. Confirmar numa chamada real
   se "shooting" + opponent_stats=True devolve as colunas xG e xGA esperadas.

5. [Estágio 2] Formato de temporada: FBref.__init__ aceita
   seasons: str | int | list, então 2024 (int) é válido — não é obrigatório o
   f"{temporada-1}-{temporada}" da spec, que de todo modo estaria errado para o
   Brasileirão (ano civil). Usar o int direto.

6. [Estágio 2] FBref.__init__ expõe path_to_browser e headless — a 1.9.x usa
   seleniumbase para contornar o Cloudflare do FBref. Verificar se a coleta exige um
   Chrome instalado na máquina e o que acontece se não houver (o FBREF_RATE_SLEEP de
   5s da spec pode ser insuficiente/irrelevante nesse modelo).
