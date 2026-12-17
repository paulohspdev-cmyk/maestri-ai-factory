# Equipe forte e econômica — V6: Claude-first, Cursor efetivo, Codex reserva

O proprietário relata que Claude Max oferece mais autonomia no uso dele e Codex atinge o limite rapidamente. Esta é a preferência operacional dele, não benchmark universal; medir janelas e custo por WP aceita. Claude é líder e executor principal. Cursor é parte obrigatória do teste de núcleo, não opcional. As quatro CLIs confirmadas ainda precisam passar smoke no Maestri.

| Perfil/assento | Modelo inicial | Tarefa |
|---|---|---|
| Claude Maestro | Sonnet | Planejamento, comunicação, decisões e contrato |
| Claude Programador | Sonnet | Construção principal, arquitetura e correções complexas |
| Claude Operador | Haiku | Windows, scripts, triagem, tarefas pequenas e comprovadas |
| Cursor Programador/QA | Modelo rápido ou padrão disponível em agent | Segundo construtor, lint/refatoração, testes e revisão cruzada independente de Claude |
| Antigravity | Modelo rápido/padrão confirmado em agy models | Design, frontend, pesquisa e navegador |
| Codex A reserva | Sol/alternativa disponível | Especialista em bug difícil, análise e integração |
| Codex B reserva (se independente) | Sol/alternativa disponível | Revisão crítica independente, reprodução complexa |
| Claude Opus | Sob demanda | Exceção premium justificada |

Núcleo de cinco terminais no máximo: Maestro + dois Claude trabalhadores + Cursor + Antigravity. Nunca abrir todos se não houver WPs úteis. Codex substitui slot de worker, não aumenta concorrência. Uma conta Claude Max, sem multiplicar cotas: dois workers autorizados em OK, um em WARN; HOLD/UNKNOWN/STALE bloqueiam claim. Um worker por cada outra conta, uma GUI por vez. Observe também as janelas de uso, RAM, latência e carga real. Se Maestro precisar usar a própria cota, pause workers antes de esgotá-la.

## Roteamento
- Simples: script determinístico primeiro; Haiku para operação/teste confirmado e código pequeno; Cursor econômico/Antigravity rápido.
- Código/arquitetura: Claude Sonnet como construtor principal, Cursor padrão segundo construtor, Antigravity no frontend. Não use Codex para rotina.
- QA: Cursor se autor Claude/Antigravity; Antigravity se autor Cursor; execução de testes automatizados em perfil apto. Outra conta deve revisar o autor.
- Codex A especialista/revisor e Codex B reserva adicional (se independente): use somente motivo registrado pelo Maestro e `--allow-reserve`. Se nenhum núcleo tiver capacidade comprovada, Maestro também pode autorizar fallback. Caso limite de Codex esteja alto/desatualizado, não inicie.
- Opus apenas se dificuldade/risco justificar, com orçamento autorizado. Depois de duas tentativas sem progresso, reavalie método/contrato. OT sempre offline, simulador isolado, sem operação física, revisão de domínio habilitada.

## Ondas por projeto
| Projeto | Construção | QA |
|---|---|---|
| SaaS | Claude Sonnet backend/integração; Cursor segundo builder; Antigravity UI | Cursor/Antigravity independente conforme autor |
| Site | Antigravity design; Cursor e Sonnet implementação | outro fornecedor + navegador |
| Android | Sonnet arquitetura/Android; Cursor código; Antigravity UI | build/emulador, outro fornecedor |
| IHM offline | Sonnet domínio; Haiku operador GUI; Cursor scripts | simulador e revisão independente |
| PLC offline | Sonnet engenharia offline; Cursor ferramentas; Haiku GUI conhecida | simulador, revisor independente e engenheiro; Codex reserva crítica |

## Ferramentas por fornecedor
- Claude Code: `claude --model haiku`, `--model sonnet`, `--model opus`, aliás opusplan opcional para planejamento Opus/executar Sonnet. `--effort` onde suportado; o plano Max e a seleção /model determinam disponibilidade. [Model config](https://code.claude.com/docs/en/model-config), [permissions](https://code.claude.com/docs/en/permissions).
- Codex: use codex CLI nativo e confirme suporte às flags: `--model`, `-c model_reasoning_effort=medium`, `--sandbox workspace-write --ask-for-approval on-request`. Confirmar CLI e preset; modelo via /model. [Modelos](https://learn.chatgpt.com/docs/models?surface=cli), [CLI](https://developers.openai.com/codex/cli/reference), [config](https://learn.chatgpt.com/docs/config-file/config-reference).
- Antigravity: `agy models`, `agy --model <ID> --effort low`; `agy usage --json` se disponível na versão; `--mode auto` somente sandbox suportado ou `--mode accept-edits`; `agy mcp` e /mcp. [CLI](https://antigravity.google/docs/cli/reference/), [permissões](https://antigravity.google/docs/permissions/).
- Cursor: `agent` confirmado pelo usuário; versão, ajuda, disponibilidade de modelos e comunicação ainda a provar. [Mudanças CLI atual](https://docs.grok.com/build/whats-new). Não migrar automaticamente para grok.
- Maestri: [Maestro](https://www.themaestri.app/en/docs/maestro), [Terminais](https://www.themaestri.app/pt-br/docs/terminals). Use nomes de presets confirmados e maestri recruit --help; sempre teste ask/check. Não confundir conta lógica do kit com nome real do app.

## Controle de execução
Copie config/readiness.example.json para .factory/local/readiness.json, preencha verified=true, presetName e somente capacidades que passaram smoke; métodos Windows comprovados. Nenhum segredo. Antes de recomendar, registre cotas de todas as janelas reais, faça `factoryctl status` (JSON) e grave em .factory/local/status.json em UTF-8. 
```powershell
python .factory/scripts/route_task.py --task gui-script --difficulty simple --readiness .factory/local/readiness.json --status .factory/local/status.json
python .factory/scripts/route_task.py --task review --author-account claude-principal --readiness .factory/local/readiness.json --status .factory/local/status.json
```
Use --active-workers para informar terminais reais, --active-profile para cada preset ocupado, --gui-busy quando houver operador, --attempt após falha, --allow-premium somente decisão registrada. UNKNOWN/STALE/HOLD e capacidades não validadas não recomendam agente; WARN prefere outro núcleo OK; Codex exige --allow-reserve. Para tarefa especializada use --task specialist; para revisão crítica --task critical-review --author-account <conta> --allow-reserve. Roteador apenas recomenda; claim e limites continuam controlados por factoryctl/Maestro. Status é snapshot; regenere antes de cada decisão. A ferramenta não autentica quem está no terminal nem coleta quota automaticamente.

## V9 — conta Codex nativa
Use `codex` para todas as reservas. Os IDs codex1-/codex2- são perfis lógicos antigos, não executáveis. codex-a representa a conta padrão, codex-b fica disabled até confirmar outra conta real em Configurações → Agentes → Contas; escolher em preset ou maestri recruit --account <nome real> quando disponível. Para habilitar B, valide login/distinção, cotas e smoke de comunicação, marque enabled=true em agent-routing local e independentCodexAccounts=true no readiness. Se só houver uma conta, Codex A pode revisar trabalho de outro fornecedor. Nunca tratar alias como outra conta ou tentar contornar limites. [Terminais](https://www.themaestri.app/pt-br/docs/terminals), [Troubleshooting Windows](https://www.themaestri.app/pt-br/docs/troubleshooting).
