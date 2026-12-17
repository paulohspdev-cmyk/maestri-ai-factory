# Estado final da instalação (V10.5, 2026-12-17)

## Agentes operacionais (todos com smoke real)
| Preset Maestri | Modelo / CLI | Uso | Conta de cota |
|---|---|---|---|
| AF Maestro Sonnet | Claude Sonnet (auto) | Maestro | claude-principal |
| AF Sonnet Programador / AF Haiku Operador | Claude Sonnet / Haiku | construção / operador Windows | claude-principal |
| AF Cursor | Cursor `agent --auto-review` | QA, segundo programador | cursor |
| AF Antigravity | Gemini 4 Carbon (`agy --mode auto`) | design/frontend | antigravity |
| AF Codex Sol / AF Codex Terra | Codex conta 1 | revisão independente (reserva) | codex-a |
| **AF Codex Conta 2** | Codex conta 2 (`CODEX_HOME=~/.codex2`, plano free) | reserva/revisão independente | codex-b |
| AF DeepSeek Flash / AF MiMo Flash / AF Nemotron Lightning / AF Nemotron Super VL | OpenCode, modelos `-free` | trabalho de custo zero, só projetos não confidenciais | opencode-free |
| AF Nemotron OpenRouter | OpenCode + OpenRouter `:free` | alternativa; **NÃO VERIFICADO** (credencial não chega ao pedido) | — |

Roles globais: 19 AF-* do kit + `AF-Gratuito`. Skills: 21 em `.claude/skills` e `.agents/skills`. Partituras AF importadas: 9. MCP: `windows-mcp 0.9.1` (escopo de usuário). Revisor sempre diferente do autor e de outra conta lógica; `claim` bloqueia caminhos em conflito; escalada de decisões só via Maestro (`DECISION_REQUEST`).

## Conta 2 do Codex (comprovada)
Duas contas independentes: a conta 1 mostra janelas de 5 h e semana (plano pago); a conta 2 mostra `plan_type: free` e uma única janela de 30 dias, com consumos diferentes. Login preservado (`codex login status` nas duas). Config da conta 2 recebeu só o bloco de autonomia (backup em `backup-config-codex2*`). O preset inicia **dentro** da pasta do projeto (sem `--add-dir`, pois a conta 2 não tem confiança de pasta e cairia em somente leitura). Teste: terminal reconhecido como `AF-Codex2`, resposta ao Maestro e tarefa curta (arquivo criado). Modelo padrão do plano free: GPT-6-Luna.

## Cotas monitoradas
`python -I scripts/refresh_quotas.py <projeto>` lê automaticamente: Antigravity (`agy usage`), Codex conta 1 e 2 (logs de sessão, hora do evento), Claude (statusLine → `~/.claude/af-rate-limits.json`). `python -I scripts/opencode_free.py budget <projeto>` registra `opencode-free` (orçamento **local** de 200 chamadas/dia sobre `opencode stats`). Cursor: leitura manual do rodapé (`quota-set`). Sem leitura recente → STALE, e o `claim` é bloqueado.

## Limitações
- Claude pede confiança uma vez por pasta nova; Codex conta 2 não tem confiança de pasta (usar o preset, que entra na pasta do projeto).
- `codex-a` fica STALE até o Codex rodar de novo; Cursor depende de leitura manual.
- Modelos gratuitos do OpenCode: tempo limitado, limites não documentados, 3 de 4 coletam feedback; código deles exige revisão (Super VL gerou bug sutil).
- OpenRouter/NVIDIA Build: não funcionam por falta de credencial válida no pedido; nenhuma chamada paga foi feita.
- Detecção de conflito é no `claim`, não trava de arquivo. Não testado: simultaneidade de escrita real.
- Windows MCP só age com o desktop ocioso 10 s. Playwright/`qa-browser.cjs` não instalado.
- Semgrep local com poucas regras; gitleaks/semgrep em `D:\maestri\tools` (não versionado).

## Começar um projeto
1. `python scripts/new_project.py --kind site|saas|android|ihm|plc <pasta>`; edite `.factory/BRIEFING.md`.
2. No Maestri (Maestro Mode), abra a pasta como workspace e use a partitura `AF · Fábrica dinâmica`; ela recruta só após definir escopo.
3. Recrute pelos presets acima (`maestri recruit "Nome" --preset "AF …" --role "AF-…" --dir <pasta>`); use `scripts/maestri_ask_safe.py` para a primeira mensagem.
4. Antes de reivindicar WPs: `scripts/refresh_quotas.py <pasta>`; depois `factoryctl task-add / claim / submit / review`.
5. Antes de entregar: `scripts/security_gate.py <pasta>`, `quality_gate.py` e `secret_scan.py --git-staged`. Push só com autorização do dono.
