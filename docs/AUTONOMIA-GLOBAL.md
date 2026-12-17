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
