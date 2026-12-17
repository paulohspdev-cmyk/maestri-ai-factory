# Teste de aceitação da fábrica no ambiente real
A validação do kit em Python verifica estrutura e scaffold; não comprova a execução do Maestri.

| Gate | Executar | Evidência |
|---|---|---|
| T1 | `python scripts/validate_factory.py` | saída PASS |
| T2 | Workspace novo, role discovery, Maestro | roles visíveis e líder indicado |
| T3 | Recrutar colega real, ask/check e resposta | mensagem e registro de terminal |
| T4 | Confirmar diferença entre dois presets/contas Codex | disponibilidade confirmada sem mostrar tokens |
| T5 | Projeto piloto Site: uma lista local com adicionar/remover item | artefatos, build, execução e QA independente |
| T6 | Opcional: Windows MCP em aplicativo inofensivo | snapshot e arquivo local, sem instalação/segredos |
| T7 | Opcional: IHM/PLC offline isolado com IDE e simulador confirmado | artefatos e evidências, nenhuma operação física |

Se um gate falhar, abra WP de diagnóstico. Não declare a fábrica pronta para uso amplo até comunicação e piloto passarem. O piloto deve demonstrar que não foi somente o líder produzindo: ao menos um agente diferente construiu e outro revisou. Sem evidência, marque NÃO VERIFICADO.
## V3
`python scripts/check_all.py` executa validação dos roles/partituras, scaffold, testes do controle local, skills e rotinas. No piloto site, use `pilots/01-site/BRIEFING.md` e `qa-browser.cjs` (dependência Playwright instalada separadamente). A suíte não substitui teste real no Maestri e não abre o navegador sozinha. Confirme claims, comunicação e evidência de outro agente no piloto.

## V4
Suíte integrada testa fixtures de defeitos e duplicação, bloqueio de gate, fingerprint stale, evidência alterada e integração de Cursor habilitada logicamente; Claude concorrente e Codex reserva. No piloto real verifique também auditoria, testes funcionais independentes e execução do preset Cursor antes de recrutar.
