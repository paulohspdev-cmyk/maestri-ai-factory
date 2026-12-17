# Autonomia global segura (V10) — Claude Code, Codex, Cursor, Antigravity

Objetivo: o usuario escolhe qualquer pasta, em qualquer unidade, e os quatro agentes trabalham sem pedir autorizacao para operacoes rotineiras, **sem desligar protecoes**. Politica em `config/global-autonomy.json`; aplicador `scripts/apply_global_autonomy.py` (padrao: simulacao; `--apply` grava; `--presets` ajusta presets Maestri; backup automatico; so mescla, nunca remove credenciais/modelos).

```powershell
python -I scripts/apply_global_autonomy.py                       # simulacao
python -I scripts/apply_global_autonomy.py --apply --presets --backup D:\maestri\backup-config
python -I scripts/test_global_autonomy.py                        # testa em perfil falso
```

## O que e aplicado
| Ferramenta | Arquivo | Efeito |
|---|---|---|
| Claude Code | `%USERPROFILE%\.claude\settings.json` | `defaultMode: auto` (classificador); allow de leitura/build/teste/git local; ask para instalar, `git push/pull/merge`, GUI mutavel e MCP PowerShell/Registro/Processo/Arquivos; deny para `rm -rf`, `git reset --hard`, `git clean`, `push --force`, `curl|sh`, `reg delete`, formatacao, `Set-ExecutionPolicy` e leitura de `.env`, `*.pem`, `*.key`, `~/.ssh`, `~/.aws`, `~/.claude.json`. |
| Codex | `%USERPROFILE%\.codex\config.toml` | `approval_policy=on-request`, `sandbox_mode=workspace-write` (bloco marcado, nao sobrescreve valor existente). `[windows] sandbox` preservado. |
| Cursor | `%USERPROFILE%\.cursor\cli-config.json` | allow de Shell rotineiro e deny de rm/del/format/push e segredos; `approvalMode=allowlist` mantido. |
| Antigravity | `%USERPROFILE%\.gemini\antigravity-cli\settings.json` | `trustedWorkspaces` com `C:\` e `D:\` (acrescente outras unidades). |
| Claude MCP | escopo usuario | `windows-mcp==0.9.1` via `uvx` (stdio local). Leitura de tela liberada; clique/digitacao/App continuam pedindo, exceto no workspace do operador (`.claude/settings.json` do projeto). |

## Presets Maestri dinamicos
Os presets `AF ...` usam o modo automatico de cada CLI **sem bypass** e descobrem o projeto sozinhos:
`--add-dir "$(if ((Get-Location).Path -match '\\.maestri\\roles\\') {(Resolve-Path ../../..).Path} else {(Get-Location).Path})"`.
- Claude: `--permission-mode auto`. Cursor: `--auto-review --trust`. Antigravity: `--mode auto`. Codex: `--approve-for-me` (**nao combine com `--sandbox`**: a CLI recusa) e `--no-daemon`.
- Nunca use `--yolo/--force`, `--dangerously-*`, `bypassPermissions` ou `danger-full-access`.

## Limitacoes comprovadas (leia antes de prometer "tudo automatico")
1. **Claude: confianca de pasta.** O Claude exibe uma vez o dialogo "Yes, I trust this folder" em cada pasta nova. Nao ha flag; automatizar exigiria editar `~/.claude.json` (credenciais) e foi **bloqueado** pelo classificador. Aceite uma vez por pasta.
2. **Codex: `exec` fora de git** exige `--skip-git-repo-check`; confianca de raiz de unidade (`[projects.'D:\']`) **nao** propaga para subpastas. No terminal interativo do Maestri nao ha prompt.
3. **Cursor:** o trust e por pasta; `--trust` (nos presets) o concede na primeira execucao e persiste.
4. **Antigravity:** nao ha formato de allow-list de comandos conhecido; o modo `auto` aprova edicoes e comandos seguros. Confirme que `trustedWorkspaces` de raiz cobre subpastas no seu ambiente (testado: sim para `C:\` e `D:\`).
5. **Windows MCP** so atua com o desktop livre por 10 s; GUI mutavel nao e liberada globalmente (prompt injection).
6. Cotas e logins nao sao alterados; o kit nunca guarda credenciais.

## V10.1 — cotas automáticas, envio seguro, segredos
- `scripts/refresh_quotas.py <projeto>` lê só medidores reais: Antigravity (`agy usage`), Codex (último `rate_limits` nos logs de `~/.codex/sessions`, com a hora do evento) e Claude (`~/.claude/af-rate-limits.json`, gravado pelo `statusLine` `claude_statusline_cache.py`, que guarda só percentuais). Cursor segue por leitura do rodapé. Sem leitura nova a cota fica STALE e o claim é bloqueado. O `statusLine` só é instalado se o usuário não tiver um.
- `scripts/maestri_ask_safe.py "AF-Nome" "msg"`: espera o terminal ficar pronto, confere que a mensagem apareceu e reenvia uma vez se foi perdida.
- `scripts/secret_scan.py [pasta] [--git-staged]`: scanner local mínimo com saída mascarada. O `quality_gate` não detecta segredos; use este e, com autorização de instalação, `gitleaks`/`semgrep` do catálogo. Rode `--git-staged` antes de cada commit.
- Conflito de caminhos: o `claim` do `factoryctl` bloqueia WPs com o mesmo arquivo ou pasta pai. É controle de reivindicação, não trava de sistema de arquivos.

## V10.2 — ferramentas de segurança locais
- **Instalado (fontes oficiais, com autorização do dono):** Gitleaks 8.30.1 via `winget install --id Gitleaks.Gitleaks --exact --source winget`; Semgrep 1.189.0 via PyPI em venv isolado `D:\maestri\tools\semgrep-venv` (não altera o Python global; a pasta `tools/` não é versionada).
- **Uso:** `python -I scripts/security_gate.py <projeto>` roda gitleaks (`dir --redact`, offline), semgrep (somente `config/semgrep-local.yml`, `--metrics=off`, sem registry/`--config auto`) e `secret_scan.py`. Nenhum código é enviado a serviço externo. Evidência: `<projeto>/.factory/local/security-gate.json`. Códigos de saída: 0 PASS, 1 FAIL, 2 BLOCKED (ferramenta ausente: nunca vira PASS sem executar).
- **Falsos positivos:** registre em `.gitleaksignore` do projeto (impressões digitais revisadas) ou `# gitleaks:allow` na linha. O piloto tem 4 entradas (nome da chave do localStorage, não é segredo).
- **Limites:** as regras Semgrep locais são poucas (eval, innerHTML, document.write, shell=True, pickle); não substituem revisão humana nem os rulesets do registry (que exigiriam rede). `check_all` valida o gate com um segredo plantado (FAIL esperado) e aceita PASS/BLOCKED no caso limpo.
- **Cotas Claude:** confirmado que `~/.claude/af-rate-limits.json` é gravado pelo statusLine (só percentuais e resets) e que `refresh_quotas.py` o consome.

## V11 — Windows MCP rotineiro sem confirmação
Autorizado pelo proprietário (2026-12-17): `App, Click, Type, Shortcut, Scroll, Move, MultiSelect, MultiEdit, Clipboard, Notification` passam a `allow` em `~/.claude/settings.json` (e saem de `ask`, que vence `allow`). Permanecem em `ask`: `PowerShell`, `Registry`, `Process`, `FileSystem` do Windows MCP (use Bash, onde os `deny` de destrutivos valem). Denies de credenciais/destruição/git push inalterados. O controle do desktop continua cedendo ao usuário (`ControlStatus`): mouse/teclado do usuário preempta o agente por 10 s; tente de novo após esperar.
OpenCode: `shell *` passou de `ask` para `allow`, com denies ampliados (del /s, rd /s, Remove-Item -Recurse, format, diskpart, bcdedit, shutdown, reg delete, Set-ExecutionPolicy, git push -f, Invoke-Expression, curl|sh). Cursor/Antigravity: já em modo automático (`--auto-review --trust`, `--mode auto`, `trustedWorkspaces`); nenhuma regra ASK adicional encontrada. Codex: `approval_policy=on-request` + `--approve-for-me`; confiança de pasta por projeto em `[projects.'<pasta>'] trust_level="trusted"` (config.toml). `scripts/apply_global_autonomy.py` aplica com backup e é idempotente (`ask_remove`).
