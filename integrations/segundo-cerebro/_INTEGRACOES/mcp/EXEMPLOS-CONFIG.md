# Exemplos de configuracao do servidor MCP `segundo-cerebro` (somente documentacao)

> Nada aqui foi aplicado as configuracoes reais dos agentes. Copie manualmente SO apos decisao do Maestro.
> Servidor: `python -I "<VAULT>\_FERRAMENTAS\mcp\sc_mcp.py" --vault "<VAULT>"` (stdio, sem rede).
> Nivel: variavel `SC_MODO` = `leitura` (padrao; sem escrita) ou `propor` (habilita `sc_propor_alteracao`, grava so em `_REVISAO/`).
> **Nunca** apontar clientes que enviem contexto a modelos gratuitos/externos nao aprovados para o vault real (R11):
> notas confidencial/restrito ja nao saem pelo MCP, mas o restante (publico/interno) sim.

Legenda: **VERIFICADO** = executado de verdade em 2026-12-17 contra `<SANDBOX>\vault` (sintetico), sem tocar config global; **NAO VERIFICADO** = apenas documentado.

## Claude Code — VERIFICADO (via `--mcp-config`); `claude mcp add` NAO VERIFICADO
Teste real (config temporaria, nao altera nada global/projeto):
```
claude -p "<prompt>" --mcp-config <SANDBOX>\clientes\mcp-claude.json --strict-mcp-config --allowedTools "mcp__sc" --output-format json
```
`mcp-claude.json`:
```json
{"mcpServers":{"sc":{"command":"python","args":["-I","<VAULT>\\_FERRAMENTAS\\mcp\\sc_mcp.py","--vault","<VAULT>"]}}}
```
Registro permanente (NAO VERIFICADO; altera config do usuario/projeto):
```
claude mcp add --scope local sc -- python -I "<VAULT>\_FERRAMENTAS\mcp\sc_mcp.py" --vault "<VAULT>"
```

## Codex — VERIFICADO (via `-c`); `config.toml` permanente NAO VERIFICADO
Teste real (override por linha de comando; em `codex exec` e preciso aprovar as ferramentas, pois nao ha aprovacao interativa):
```
codex exec --skip-git-repo-check --ephemeral -s read-only \
 -c 'mcp_servers.sc.command="python"' \
 -c 'mcp_servers.sc.args=["-I","<VAULT>\\_FERRAMENTAS\\mcp\\sc_mcp.py","--vault","<SANDBOX>\\vault"]' \
 -c 'mcp_servers.sc.default_tools_approval_mode="approve"' "<prompt>"
```
Equivalente em `~/.codex/config.toml` (NAO VERIFICADO em arquivo):
```toml
[mcp_servers.sc]
command = "python"
args = ["-I", "<VAULT>\\_FERRAMENTAS\\mcp\\sc_mcp.py", "--vault", "<VAULT>"]
default_tools_approval_mode = "approve"   # somente ferramentas de leitura; use "prompt" com SC_MODO=propor
```

## Cursor — NAO VERIFICADO
Nao testado por decisao da fabrica (cota nao observada bloqueia; `cursor-agent` tambem nao estava no PATH). Procedimento: criar `.cursor/mcp.json` (projeto) ou `~/.cursor/mcp.json`:
```json
{"mcpServers":{"segundo-cerebro":{"command":"python","args":["-I","<VAULT>\\_FERRAMENTAS\\mcp\\sc_mcp.py","--vault","<VAULT>"],"env":{"SC_MODO":"leitura"}}}}
```
Validar com uma chamada a `sc_buscar` e a `sc_ler_nota` de nota inexistente (deve responder "Nota nao encontrada ou acesso negado.").

## Antigravity (`agy`) — VERIFICADO (2026-12-17, vault sintetico)
Estado inicial: `agy mcp list` -> "No MCP servers configured." `add` grava na config do usuario; por isso: add -> testar -> remove -> provar.
```
agy mcp add sc -- python -I "<VAULT>\_FERRAMENTAS\mcp\sc_mcp.py" --vault "<SANDBOX>\vault"
agy mcp list      # sc  stdio  enabled
agy -p "Chame sc_listar_categorias e depois sc_buscar com consulta alfaunico..." --settings agy-settings.json
agy mcp remove sc ; agy mcp list   # -> "No MCP servers configured." (estado inicial restaurado)
```
Em modo headless o `agy -p` NEGA a permissao `mcp` (nao ha como perguntar). Solucao sem `--dangerously-skip-permissions` e sem editar settings.json: `--settings agy-settings.json` (so da sessao, nao salvo) com `{"permissions":{"allow":["mcp(sc)","mcp(sc:*)","mcp(sc/*)"]}}` (nao isolado qual das regras bastou). Ambas as ferramentas responderam e a auditoria do MCP registrou as chamadas.
Config permanente (NAO aplicada): `agy mcp add sc -- python -I ...sc_mcp.py --vault "<VAULT>"`.

## OpenCode — VERIFICADO (2026-12-17, modelo `opencode/deepseek-v4.1-flash-free`, so vault sintetico)
`OPENCODE_CONFIG` nao foi honrado, mas `OPENCODE_CONFIG_CONTENT` (JSON inline, nada gravado) funciona:
```
OPENCODE_CONFIG_CONTENT="$(cat opencode.json)" opencode mcp list     # ✓ sc  connected
OPENCODE_CONFIG_CONTENT="$(cat opencode.json)" opencode run --auto -m opencode/deepseek-v4.1-flash-free "Chame sc_listar_categorias e sc_buscar alfaunico..."
```
`opencode.json`:
```json
{"$schema":"https://opencode.ai/config.json","mcp":{"sc":{"type":"local","command":["python","-I","<VAULT>\\_FERRAMENTAS\\mcp\\sc_mcp.py","--vault","<SANDBOX>\\vault"],"enabled":true}}}
```
`--auto` aprova permissoes nao negadas. NUNCA usar modelo gratuito com o vault real (R11): o conteudo publico/interno iria a terceiros.

## Cliente do SDK oficial (`mcp` 2.3.0) — VERIFICADO
`ClientSession` + `stdio_client` conectou ao servidor stdlib: initialize 2025-06-18, tools/list (7), chamadas ok, `sc_excluir` -> `MCPError: Unknown tool`. Script: `<SANDBOX>\clientes\sdk_client.py` (venv `<SANDBOX>\venv-sdk`).

## Ferramentas expostas
`sc_buscar`, `sc_listar_categorias`, `sc_metadados`, `sc_ler_nota`, `sc_relacionamentos`, `sc_verificar_links`, `sc_localizar_template` e (so com `SC_MODO=propor`) `sc_propor_alteracao`. Nao existem ferramentas de exclusao, execucao ou configuracao.
Notas `confidencial`/`restrito`, sem campo `confidencialidade`, com frontmatter malformado ou fora do formato estrito sao tratadas como inexistentes (links para elas aparecem como `[oculto]` ou apenas contados).
