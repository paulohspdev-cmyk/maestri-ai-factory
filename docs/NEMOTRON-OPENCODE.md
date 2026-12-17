# Nemotron 3 Ultra via OpenCode (somente endpoints gratuitos)

## Comprovado (2026-12-17)
- **OpenCode 2.6.1** instalado de `npm install -g @opencode/cli` (pacote indicado na documentação oficial opencode.ai/docs; mantenedor e repositório `anomalyco/opencode`). O pacote antigo `opencode-ai` (1.x) não foi usado. O npm avisou que o script `postinstall` não está em `allowScripts`; o binário funcionou sem ele.
- **Catálogos públicos (sem chave, nenhum código enviado):**
  - NVIDIA Build `https://integrate.api.nvidia.com/v1`: modelo `nvidia/nemotron-3-ultra-550b-a55b` listado. Serviço *trial* (NVIDIA API Trial Terms), para prototipagem; limites de taxa.
  - OpenRouter: `nvidia/nemotron-3-ultra-550b-a55b:free` (preço 0/0, contexto 1M, suporta tools). **A variante sem `:free` cobra** (US$0,30 entrada / US$1,20 saída por 1M tokens) e não está configurada.
- `config/opencode-nemotron.jsonc` (copiado para `~/.config/opencode/opencode.jsonc`, que estava vazio): o OpenCode lista `nvidia-build/nvidia/nemotron-3-ultra-550b-a55b` e `openrouter-free/nvidia/nemotron-3-ultra-550b-a55b:free`.
- Permissões (ordem, vale a última que casar): leitura/edição liberadas; `shell` pergunta, com allow para git somente-leitura, `ls`, `node`, `python -I`, `npm test`; **negados** `git push`, `git reset --hard`, `git clean`, `rm -rf`, `curl|sh`, leitura de `.env`/`.pem`/`.key`/`.ssh`/`.aws`, e **`webfetch`/`websearch`** (para o código não sair do projeto); `external_directory` pergunta. Não se usa `--auto`.
- Preset Maestri `AF Nemotron` (`opencode "<pasta do projeto dinâmica>"`, não é Maestro) e role global `AF-Nemotron` (reserva de custo zero, só projetos descartáveis/públicos, não aprova o próprio trabalho, dúvidas vão ao Maestro como `DECISION_REQUEST`).

## NÃO VERIFICADO (exige conta/chave do dono)
Chamada real ao modelo, programação, execução de comandos, edição de arquivos, revisão de código, comunicação com o Maestro e medidor de cota. Dependem de `NVIDIA_API_KEY` (build.nvidia.com) ou `OPENROUTER_API_KEY`.

## Privacidade e custo
Endpoints gratuitos/trial podem registrar prompts: **nunca** enviar código confidencial, dados pessoais ou industriais/PLC. Use só projetos descartáveis ou públicos. Chaves ficam no armazenamento do OpenCode (`opencode auth login`) ou em variável de ambiente; nunca em arquivos versionados.
