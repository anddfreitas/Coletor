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

## Próximo passo
Após o commit do Estágio 0 e criação da branch feature/implementacao:
Iniciar Estágio 1 — implementar config.py e database/supabase_client.py

## Decisões tomadas
- Raiz do projeto é a pasta v1/ (não uma subpasta coletor/) — spec atualizada de acordo
- Janela da UI: 1300 × 750px (a spec tinha 1100 × 680 e 1300 × 750 em pontos diferentes;
  adotado 1300 × 750, que é o que comporta o layout de 3 colunas + 2 LogPanels lado a lado)
- LogPanel é componente reutilizável instanciado duas vezes (API-Football e FBref)
- Dois workers independentes: ColetaWorker e ColetaFBrefWorker
- Coleta por intervalo de datas com checkpoint persistido no Supabase
- Cota diária da API-Football controlada via tabela coleta_cota_diaria no Supabase
- FBref acionado por botão separado, log separado, worker separado

## Pendências e observações
Quatro pontos abertos identificados na leitura da spec — resolver no estágio indicado:

1. [Estágio 3] Fase 0 do orchestrator gasta 1 requisição por fixture agendado.
   Com 95 req/dia e uma rodada de 10 jogos, são 10 requisições para o que caberia em 1
   (a API retorna todos os jogos de uma data). Avaliar agrupar os agendados por data.
   Além disso, get_fixture_ids_by_status() retorna só IDs — a Fase 0 precisa também da
   data_jogo de cada fixture, que nenhum contrato do SupabaseClient fornece hoje.

2. [Estágio 3] deve_reprocessar_agendados(checkpoint) tem descrição incompatível com a
   assinatura: o comentário diz "retorna True se existem fixtures agendados no banco",
   mas a função só recebe o checkpoint, sem acesso ao banco. Adotar a regra concreta
   ("última coleta há mais de 3 horas") e definir o retorno quando checkpoint is None.

3. [Estágio 2] FBref: o formato de temporada f"{temporada-1}-{temporada}" só vale para
   ligas europeias — o Brasileirão é ano civil e o soccerdata espera "2024".
   E read_team_season_stats(stat_type="shooting") fornece xG, mas não xGA, que a tabela
   raw_fbref_xg exige. Verificar a API do soccerdata 1.7.0 antes de implementar.

4. [Estágio 1] Ambiente local tem apenas Python 3.14.6 instalado (py -0).
   pandas==2.2.2 e PyQt6==6.7.1 não têm wheels para cp314 — o pip install vai falhar.
   Instalar um Python 3.11/3.12 para o venv, ou repactuar as versões do requirements.txt.
