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
Estágio: 1 — Configuração e banco de dados — concluído (schema v2), aguardando commit.

## Arquivos implementados
- config.py — completo (constantes, .env, logging INFO, COLETA_ORIGEM)
- database/supabase_client.py — completo (19 métodos: 16 do contrato original + 3 da
  dimensão de times)
- schema.sql — completo (9 tabelas, 2 índices, 2 views), ainda NÃO executado no Supabase

## Modelagem do banco (schema v2) — decidido, não reabrir
- `liga_id` é COLUNA, nunca nome de tabela. Tabela por liga daria 40 tabelas, nome montado
  dinamicamente em todo query e UNION de 10 para consulta cross-liga — para um volume
  (~19k fixtures) que um índice resolve
- Uma tabela por FONTE (`raw_api_football_*` vs `raw_fbref_*`). Camada raw fiel à origem,
  sem reconciliação na ingestão; as fontes têm granularidade diferente
- A ponte entre fontes é `dim_time` + `dim_time_alias`, resolvida nas views
  `vw_fbref_xg_conciliado` e `vw_fbref_times_sem_mapeamento`. `raw_fbref_xg` continua
  guardando o nome exatamente como o FBref escreve
- Matching de nomes é explícito: sem alias cadastrado, o coletor loga aviso. Nunca casar
  por similaridade — junção errada silenciosa é pior que junção ausente
- Cota contabilizada por `(data, origem)`. Sem a coluna `origem`, com uma chave da
  API-Football por dev, um consumiria o contador do outro e a coleta pararia aos 95
  somados em vez de 95 para cada um
- `schema.sql` é a fonte da verdade do DDL; a spec traz só o resumo, para não divergir

## Arquivos pendentes
- collector/api_football.py — não iniciado (Estágio 2)
- collector/fbref.py — não iniciado (Estágio 2)
- core/checkpoint.py — não iniciado (Estágio 3)
- core/orchestrator.py — não iniciado (Estágio 3)
- ui/widgets/log_panel.py — não iniciado (Estágio 4)
- ui/widgets/stats_panel.py — não iniciado (Estágio 4)
- ui/worker.py — não iniciado (Estágio 4)
- ui/app.py — não iniciado (Estágio 4)
- main.py — placeholder; implementação completa no Estágio 5

## Ambiente local
venv/ criado com Python 3.14.6 e requirements.txt instalado (tudo em wheel).
Verificado: supabase 2.31.0, httpx 0.27.2, pandas 2.3.3, soccerdata 1.9.1, PyQt6 6.7.1 e
python-dotenv 1.0.1 importam; QApplication instancia (testada offscreen).
Interpretador: venv/Scripts/python.exe

## Estado do banco — VALIDADO CONTRA O SUPABASE REAL
schema.sql v2 executado no Supabase. RLS habilitado em todas as tabelas.
SUPABASE_KEY no .env deve ser a chave **secret** (sb_secret_...) ou a legada
service_role — as duas ignoram RLS. A chave publishable NÃO serve: respeita RLS e,
sem políticas, faz todo INSERT falhar e todo SELECT voltar vazio SEM erro
(falha silenciosa, difícil de diagnosticar depois).

Validação executada e aprovada (ver "Verificações feitas" abaixo):
- Leitura: 9 tabelas + 2 views + colunas do v2, todas HTTP 200
- Escrita: 30 checks cobrindo todos os upsert, inclusive o caminho de conflito
- Limpeza confirmada: as 9 tabelas voltaram a 0 linhas; contador real de cota intocado

## Próximo passo
Iniciar Estágio 2 — implementar collector/api_football.py e collector/fbref.py.
Antes do fbref.py, resolver as pendências 3 a 6 (ligas brasileiras, xGA, temporada, browser).

## Verificações feitas (não repetir do zero)
Scripts no scratchpad da sessão; recriáveis se necessário:
- suíte com cliente Supabase falso: 75 checks (contrato, on_conflict, filtros, ordenação)
- schema.sql parseado com sqlglot no dialeto postgres: 13 statements
- teste de escrita no banco real: 30 checks + limpeza verificada
Os três passaram na íntegra com supabase 2.31.0.

## Decisões tomadas
- [Estágio 1] supabase pin subiu de 2.7.4 para 2.31.0. A 2.7.4 valida a chave contra uma
  regex de JWT (client.py:61) e rejeita LOCALMENTE as chaves novas sb_publishable_/sb_secret_,
  com a mensagem enganosa "Invalid API key" — nunca chega a falar com o servidor.
  A 2.31.0 removeu essa validação. As assinaturas que o projeto usa
  (upsert com on_conflict/ignore_duplicates, order com desc) são idênticas entre as duas
- [Estágio 1] config.py define API_FOOTBALL_TIMEOUT = 10 como constante nomeada. A spec
  exige "timeout de 10s em todas as chamadas HTTP" mas não listava a constante; ficou em
  config.py em vez de literal espalhado pelo api_football.py
- [Estágio 1] SupabaseClient.__init__(url=None, key=None) cai para os valores do config e
  levanta RuntimeError citando o .env se faltarem. A spec não definia o construtor
- [Estágio 1] A camada de banco NÃO engole exceções (ao contrário do ApiFootballClient, que
  a spec manda nunca levantar). Falha de banco é erro de programação ou de schema e deve
  aparecer; quem precisa continuar apesar dela é o orchestrator
- [Estágio 1] upsert_fbref_xg faz um SELECT de existência antes do upsert. É a única tabela
  que resolve conflito por UPDATE, e sem a consulta prévia não dá para honrar o contrato
  "retorna True se inseriu novo" — o upsert com merge devolve a linha nos dois casos
- [Estágio 1] incrementar_cota faz leitura-depois-escrita, sem atomicidade. Dois devs
  coletando ao mesmo tempo podem perder incrementos; a reserva de 95/100 absorve o desvio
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
   Obs.: isso é o mapeamento de LIGA. O mapeamento de NOME DE TIME entre FBref e
   API-Football já tem lugar definido: a tabela dim_time_alias (schema v2).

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
