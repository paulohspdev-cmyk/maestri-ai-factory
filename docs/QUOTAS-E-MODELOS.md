# Estratégia de assinaturas V6

Paulo informa que Claude Max dura mais na prática e Codex atinge cotas rapidamente. Por isso priorizamos Claude Sonnet como Maestro e programador, Haiku como operador e tarefas simples, Cursor como segundo programador e revisor, Antigravity para design/frontend. Codex A/B (B condicional) ficam reserva para especialistas e revisão crítica. Nenhum valor de cota é presumido.

- Núcleo: até cinco terminais, um Maestro + quatro workers. Na conta Claude Max, até duas WPs trabalhadoras simultâneas enquanto OK (uma em WARN), sempre mesma cota compartilhada com Maestro. Outras contas: uma WP ativa por conta. Se limites/RAM/latência não comportarem, reduza o número. Não multiplique aliases por modelo.
- Meça janelas oficiais de cada conta: WARN 75%, HOLD 90%, STALE após 120 minutos ou reset informado. São limiares locais ajustáveis, não limites de assinatura. Proteja a liderança; pause trabalho novo e reduza concorrência quando WARN. Não contorne cotas.
- Cursor é núcleo habilitado no catálogo lógico; só opere após conta, comunicação, preset, modelo, capacidade e cotas confirmados. CLI `agent` informada pelo dono.
- Codex reserva exige motivo do Maestro e `--allow-reserve` no roteador, nunca compras automáticas. Para problemas dedicados: `--task specialist` e `--task critical-review --author-account ...`. Uma reserva ocupa slot existente.
- Compare duração, consumo real e retrabalho por WP aceita. Não estime por contagem de mensagens.

[Plano de equipe](PLANO-DE-EQUIPE.md), [Cursor](CURSOR.md), [controle](CONTROLE-OPERACIONAL.md). factoryctl registra medidores inseridos pelo Maestro, controla claims locais e não captura tokens nem controla automaticamente os processos. O roteador recomenda, não lança agentes.

V9: codex-a corresponde à conta padrão do comando codex. codex-b condicional e desabilitado por padrão; só usar depois de comprovar conta independente, não repetir cota.
