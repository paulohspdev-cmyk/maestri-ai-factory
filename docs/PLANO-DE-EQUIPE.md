# Equipe forte e econômica — plano de regência V5 (17/12/2026)

Objetivo: fazer trabalho real com os cinco comandos confirmados pelo proprietário. O conjunto de presets é maior que o número de terminais ativos; recrutar por necessidade. **O modelo é escolhido por tarefa, não por cargo fixo, nem por prestígio.** Começar com Maestro + até 3 trabalhadores. Claude Haiku/Sonnet/Opus compartilham Claude Max; Codex1 e Codex2 devem ser contas distintas confirmadas. Cursor fica opcional até smoke.

## Distribuição via preset
| Assento/preset | Modelo inicial | Esforço | Uso |
|---|---|---|---|
| Maestro (claude) | Sonnet | médio, quando disponível | orquestração, decisões, arquitetura comum, human interface |
| Operador rápido (claude) | Haiku | padrão/baixo, se suportado | scripts de GUI comprovados, inventário, leitura de relatórios, triagem |
| Programador Claude | Sonnet | médio | código, diagnóstico, GUI não trivial |
| Escalada Claude | Opus | médio/alto justificado | investigação difícil, arquitetura de risco, ambiguidade; não permanente |
| Codex1 econômico | GPT-6.1 Terra, se disponível | low | tarefa simples, scripts e testes |
| Codex1 principal | GPT-6.2 Sol, se disponível | medium | backend/frontend, integração, refatoração |
| Codex2 econômico | GPT-6.1 Terra, se disponível | low | executar testes, triagem de relatórios |
| Codex2 revisor | GPT-6.2 Sol, se disponível | medium | revisão independente, lógica, QA |
| Antigravity | modelo econômico/rápido confirmado por agy models (por exemplo família Flash se oferecida) | low | design, pesquisa, browser, testes |
| Antigravity padrão | modelo padrão confirmado por agy models | medium | UI complexa, frontend, E2E |
| Cursor | modelo econômico/intermediário real escolhido em agent | baixo/médio se disponível | revisão cruzada, refatoração, programação adicional |

Cláusula: nomes, aliases/flags e qualidade medidas no runtime. Não presuma que modelo existe em sua conta; use /model, /effort, agy models, help. Não mude de versão do Cursor que já funciona sem autorização. Nenhum uso premium por padrão. Use Sol/Sonnet padrão para código que demanda entendimento; Haiku não é revisor final de lógica industrial. A economia depende de custo por WP aceita (incluindo retrabalho), não só preço/token.

## Escalonar por risco
- Simples: não use AI para comando repetível quando um script/teste determinístico resolve. Use Haiku/Terra/modelo rápido para interpretar saída curta e operar roteiro estável.
- Média: Sonnet/Sol e modelo intermediário para mudanças com contratos, múltiplos arquivos, regras de negócio, diagnóstico ou GUI conhecida mas variável.
- Alta: Opus/ou modelo mais forte **apenas** quando investigação limitada falhar duas vezes, ou arquitetura/risco justificar. Maestro valida motivo e orçamento. Se método GUI falha, primeiro mude interface (API/UIA etc.), não apenas modelo.
- Revisor independente de autor e conta. Caso WP industrial seja crítica, engenheiro habilitado revisa; simulação não prova segurança funcional. Não use modelos para lógica de proteção ou operação física.

## Recrutamento por ondas
| Projeto | Onda 1 (descoberta) | Onda 2 (execução) | Onda 3 (validação) |
|---|---|---|---|
| SaaS | Maestro + Codex1/Sonnet arquiteto | Codex1 backend + Antigravity design/front + Sonnet quando necessário | Codex2 QA + Cursor revisor + integrador sob demanda |
| Site | Maestro + Antigravity designer | Antigravity ou Codex1 builder, outro front se escopo | Codex2 QA + Cursor revisor |
| Android | Maestro + Codex1 arquitetura | Codex1 Android + Sonnet especialista, Antigravity design | Codex2 test/QA + Cursor revisão |
| IHM offline | Maestro + especialista de domínio | Sonnet/Codex1 para modelo e fonte offline, Haiku operador roteiro comprovado (um GUI) | Codex2/ Cursor revisão + QA no simulador isolado |
| PLC offline | Maestro + especialista domínio | Codex1/Sonnet com engenharia offline; GUI só se necessária | revisor de domínio + simulador isolado, sem conexão física |

Não precisa todos juntos; reutilize e dispense terminais depois do handoff. Se Claude lidera e Haiku trabalha simultaneamente, ambas sessões consomem mesma quota; não criar aliases de conta por modelo. Evitar subagentes invisíveis, workflows em paralelo do fornecedor ou rotinas de alto custo sem Maestro autorizar; tarefas de revisão e teste têm valor mais que gerar relatórios repetidos.

## Ferramentas por fornecedor
- Claude Code: `claude --model haiku`, `--model sonnet`, `--model opus`, aliás opusplan opcional para planejamento Opus/executar Sonnet. `--effort` onde suportado; o plano Max e a seleção /model determinam disponibilidade. [Model config](https://code.claude.com/docs/en/model-config), [permissions](https://code.claude.com/docs/en/permissions).
- Codex: wrappers locais codex1/codex2 devem encaminhar flags: `--model`, `-c model_reasoning_effort=medium`, `--sandbox workspace-write --ask-for-approval on-request`. Confirmar CLI/wrapper; modelo via /model. [Modelos](https://learn.chatgpt.com/docs/models?surface=cli), [CLI](https://developers.openai.com/codex/cli/reference), [config](https://learn.chatgpt.com/docs/config-file/config-reference).
- Antigravity: `agy models`, `agy --model <ID> --effort low`; `agy usage --json` se disponível na versão; `--mode auto` somente sandbox suportado ou `--mode accept-edits`; `agy mcp` e /mcp. [CLI](https://antigravity.google/docs/cli/reference/), [permissões](https://antigravity.google/docs/permissions/).
- Cursor: `agent` confirmado pelo usuário; versão, ajuda, disponibilidade de modelos e comunicação ainda a provar. [Mudanças CLI atual](https://docs.grok.com/build/whats-new). Não migrar automaticamente para grok.
- Maestri: [Maestro](https://www.themaestri.app/en/docs/maestro), [Terminais](https://www.themaestri.app/pt-br/docs/terminals). Use nomes de presets confirmados e maestri recruit --help; sempre teste ask/check. Não confundir conta lógica do kit com nome real do app.

## Controle de execução
Copie config/readiness.example.json para .factory/local/readiness.json, preencha verified=true, presetName e somente capacidades que passaram smoke; métodos Windows comprovados. Nenhum segredo. Antes de recomendar, registre cotas de todas as janelas reais, faça `factoryctl status` (JSON) e grave em .factory/local/status.json em UTF-8. 
```powershell
python .factory/scripts/route_task.py --task gui-script --difficulty simple --readiness .factory/local/readiness.json --status .factory/local/status.json
python .factory/scripts/route_task.py --task review --author-account codex-a --readiness .factory/local/readiness.json --status .factory/local/status.json
```
Use --active-workers para informar terminais reais, --gui-busy quando houver operador, --attempt após falha, --allow-premium somente decisão registrada. UNKNOWN/STALE/HOLD e capacidades não validadas não recomendam agente; WARN prefere outro OK na mesma faixa. Roteador apenas recomenda; claim e limites continuam controlados por factoryctl/Maestro. Status é snapshot; regenere antes de cada decisão. A ferramenta não autentica quem está no terminal nem coleta quota automaticamente. 
