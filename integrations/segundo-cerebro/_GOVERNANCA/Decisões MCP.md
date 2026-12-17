# Decisoes MCP (WP-C) — 2026-12-17

## D1. SDK oficial `mcp` vs implementacao stdlib -> **mantida a versao stdlib**
Avaliado em venv isolado `<SANDBOX>\venv-sdk` (nada instalado no Python global nem no vault):
- Pacote: `mcp==2.3.0` (wheel sha256 `dd0c44c089d16453e8ae31a3877a0054d7a2314caaa81f5e0541b9b1734b2377`). Freeze completo: `<SANDBOX>\sdk-freeze.txt`.

| Criterio | stdlib (`sc_mcp.py`+`sc_nucleo.py`) | SDK `mcp` 2.3.0 |
|---|---|---|
| Dependencias | 0 | 28 pacotes (pydantic, starlette, uvicorn, httpx2, cryptography, PyJWT, pywin32, ...) |
| Tamanho | ~40 KB de codigo | ~79 MB de venv |
| Superficie de rede | nenhuma (so stdio) | pilha HTTP/OAuth/uvicorn presente mesmo usando so stdio |
| Supply chain | nenhuma | 28 pacotes de terceiros a fixar/auditar/atualizar (CVE) |
| Inicializacao | ~0,06 s | ~0,68 s |
| Protocolo | 2025-06-18 (+2025-03-26, 2024-11-05); sem batch/recursos/prompts | completo (resources, prompts, HTTP, auth) |
| Erros | mensagens genericas controladas (anti-oraculo) | SDK troca por "Error executing tool ..." (seguro, mas opaco) |
| Compatibilidade | Claude Code, Codex e cliente SDK conectaram e chamaram ferramentas | idem (wrapper `sdk_server.py` sobre o mesmo nucleo funcionou) |

Justificativa: o servidor precisa so de `initialize/ping/tools`; a SPEC fixa "somente stdlib"; o valor do SDK (HTTP, OAuth, resources) nao e usado e amplia a superficie de ataque. O cliente do SDK ja valida a compatibilidade do protocolo. **Reavaliar** se surgirem requisitos (resources/prompts/streamable HTTP). Se adotado no futuro: venv em `_FERRAMENTAS\mcp\.venv` (gitignored), `requirements.txt` com `--require-hashes`, e `sc_nucleo.py` reutilizado sem mudanca (ja provado pelo wrapper de teste). Como o SDK nao foi adotado, nao ha venv de runtime nem alteracao de `.gitignore`.

## D2. Camada de seguranca unica (`sc_nucleo.py`)
Todas as regras de caminho/confidencialidade vivem em `sc_nucleo.py` (sem I/O de protocolo), testada por `tests/test_mcp.py`. Qualquer adaptador (stdlib, SDK) so traduz protocolo.

## D3. Politicas fail-closed escolhidas
- Visivel = `.md` com frontmatter estrito valido E `confidencialidade` in {publico, interno}. Ausente/malformado/chave duplicada/valor desconhecido (inclui `PUBLICO` em caixa alta)/lista = restrito.
- `.base/.canvas/.json` nao tem classificacao -> **nao lidos** (extensao permitida, mas tratados como restritos). Reabrir se necessario.
- Reparse points (symlink/junction) NUNCA seguidos, mesmo apontando para dentro do vault.
- Bloqueados em qualquer profundidade: `.git .obsidian _FERRAMENTAS _REVISAO .factory .maestri .claude .agents .cursor .trash _QUALIDADE _ANEXOS _TEMPLATES _INTEGRACOES _GOVERNANCA` e qualquer nome iniciado por `.`. Templates so via `sc_localizar_template` (devolve caminho, nao conteudo).
- Links para nota oculta, inexistente ou ambigua sao indistinguiveis (`[oculto]` / contagem). Perda deliberada de utilidade: o verificador completo e o `sc links` (WP-B).
- Auditoria JSONL: `{ts, ferramenta, alvo, resultado}`; termos de busca e refs apenas como hash (`termo#`/`ref#` sha256[:16]); sem conteudo.
- `sc_propor_alteracao` so existe com `SC_MODO=propor`; limites: 10/sessao, 50/dia, 20.000 chars; nome do arquivo gerado (nao vem do cliente), modo `x` (nunca sobrescreve).
- Taxa: 120 chamadas/min.

## D4. Limitacoes conhecidas
- Symlink de arquivo nao pode ser criado sem privilegio neste Windows (WinError 1314): teste de symlink = SKIP; a defesa e a mesma de junction (reparse point ignorado) e foi exercida so com junction real.
- Canais laterais de tempo nao tratados. `sc_listar_categorias` expoe contagem agregada de visiveis por categoria e total oculto (decisao do Maestro: "contagem agregada").
- Conteudo de notas visiveis e devolvido ao modelo: injecao de prompt possivel; mitigacao apenas por `aviso` na resposta e `instructions` no initialize.

## D5. Correcoes da revisao independente (G-01..G-04, G-06) — 2026-12-17
- G-01: nenhum wikilink cru sai do servidor; `_filtra()` roda em todo valor retornado (metadados, corpo, trecho, titulos). Alvo nao visivel/ambiguo/inexistente = `[oculto]`. Busca casa sobre texto filtrado. Links Markdown `[x](y.md)` nao sao tratados (risco aceito; notas do vault usam wikilinks).
- G-02: hardlink (`st_nlink>1`) = nota nao visivel (fail-closed; hardlinks legitimos dentro do vault tambem ficam ocultos).
- G-03/G-04: toda leitura/escrita passa por `sc_winio` (validacao pelo handle + caminho final). **Limite do Windows**: sem `O_NOFOLLOW`/`openat`, a abertura por nome ainda atravessa junction em componentes intermediarios; mitigamos validando depois pelo handle e usando so o handle validado. Risco residual: janela de microssegundos em que um arquivo de proposta pode existir fora do vault antes de ser removido pelo proprio handle; pasta diaria vazia criada fora do vault em corrida extrema (removida se criada por nos). Nao ha como eliminar sem NtCreateFile relativo a handle de diretorio (fora do escopo stdlib/ctypes simples).
- G-06: limites 256 MiB totais lidos, 50.000 notas, 5 s por chamada; indice/normalizacao cacheados (invalidam por mtime/size/fileid). Memoria pior caso ~2x bytes indexados (corpo + normalizado).
- Decisao D1 (stdlib) mantida; `sc_winio.py` usa apenas `ctypes` da stdlib.

## D6. Rodada 2 — criacao relativa a handle e auditoria obrigatoria (N-G18, N-G19)
- Escrita (propostas) e auditoria usam `NtCreateFile` relativo a handles de pais validados e mantidos abertos sem FILE_SHARE_DELETE (nao podem ser trocados por junction durante a chamada). Nada e criado por caminho nominal atravessavel.
- **Auditoria obrigatoria, fail-closed**: se `_QUALIDADE\auditoria` nao puder ser validada (reparse point, caminho final fora do vault), o servidor NAO grava log, avisa uma vez no stderr e recusa todas as chamadas de ferramenta (initialize/ping/tools/list seguem funcionando). Justificativa: ferramenta sem trilha de auditoria e pior que indisponibilidade; o log nunca pode ser desviado para fora do vault.

## D7. Rodada 3 — sessao de auditoria por handle e reversao de efeitos (N-G22)
A auditoria e uma SESSAO: aberta/validada antes da acao, mantida durante a chamada, registro gravado pelo mesmo handle. Escrita so e confirmada ao cliente se o registro foi gravado; caso contrario o efeito (proposta) e revertido pelo handle e o cliente recebe erro. Limite: se a reversao tambem falhar (disco/permissao), a proposta pode permanecer dentro de `_REVISAO` (nunca fora do vault) e o servidor emite ALERTA no stderr.
