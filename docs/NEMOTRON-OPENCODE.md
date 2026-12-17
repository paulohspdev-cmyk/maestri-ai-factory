# OpenCode com modelos gratuitos (provedor nativo) e Nemotron

## Instalação (comprovada)
OpenCode 2.6.1 via `npm install -g @opencode/cli` (pacote da documentação oficial opencode.ai/docs; repositório `anomalyco/opencode`). O pacote antigo `opencode-ai` 1.x não é usado. Login nativo: `opencode auth login` (conta OpenCode). Configuração global: `config/opencode-nemotron.jsonc` → `~/.config/opencode/opencode.jsonc`.

## Modelos gratuitos validados (provedor `opencode`, somente `-free`)
Bateria em projeto descartável sintético (`criar slugify+testes`, `corrigir bug em cart.js sem tocar nos testes`, `revisar report.js`), conferida por verificador independente com casos ocultos:

| Modelo | Testes | Bug | Review | Casos ocultos | Tempo | Privacidade (docs) |
|---|---|---|---|---|---|---|
| deepseek-v4.1-flash-free | 10/10 | corrigido | 3/3 | 5/5 | 23 s | retenção zero, sem treino |
| mimo-v2.6-flash-free | 10/10 | corrigido | 3/3 | 5/5 | 94 s | feedback coletado |
| nemotron-3.5-lightning-free | 9/9 | corrigido | 3/3 | 5/5 | 181 s | feedback coletado |
| nemotron-3.5-super-vl-free | 9/9 | **corrigido com bug novo** (`qty \|\| 1` trata 0 como 1) | 3/3 | 5/5 | 92 s | feedback coletado |

Lição: os próprios testes do modelo passaram mesmo com o bug; só a verificação independente o achou. **Todo código de modelo free exige revisão por outro agente.** São gratuitos por *tempo limitado*.

## Presets e responsabilidades (Maestri)
`AF DeepSeek Flash`, `AF MiMo Flash`, `AF Nemotron Lightning`, `AF Nemotron Super VL` (comando: `Set-Location "<projeto dinâmico>"; opencode mini --model opencode/<id>`), mais `AF Nemotron OpenRouter` (alternativa). Role global `AF-Gratuito`: só projetos descartáveis/públicos, não aprova o próprio trabalho, escala dúvidas ao Maestro (`DECISION_REQUEST`), nunca troca para modelo pago. Permissões OpenCode: ver `config/opencode-nemotron.jsonc` (inclui `maestri list/ask`; nega `git push`, `rm -rf`, `.env`/chaves, `webfetch`/`websearch`).

## Comprovado no Maestri (AF-Free = AF DeepSeek Flash)
Abriu na pasta e com o modelo corretos; Maestro→worker (`PONG-FREE`); worker→Maestro (`DECISION_REQUEST WP FREE-1`), decisão devolvida e confirmada sem arquivos criados.

## Cotas e custo
- `scripts/opencode_free.py budget <projeto>` lê `opencode stats --days 0` (chamadas ao modelo = passos; custo calculado) e grava a conta `opencode-free` no factoryctl como % de um **orçamento LOCAL** de 200 chamadas/dia (`config/opencode-free.json`). Não é medidor do provedor: os limites dos modelos free não são documentados. Medido hoje: 70 chamadas = 35%, custo calculado 0.
- "Sem cobrança": todos os ids são `-free` e o `guard` bloqueia qualquer outro; `opencode stats` mostra custo 0. NÃO VERIFICADO: o saldo da conta no console do OpenCode.

## Fallback sem modelo pago
`scripts/opencode_free.py pick` devolve o próximo modelo gratuito validado disponível (prioridade 1→4, ignora o marcado indisponível/limitado ou fora do catálogo); se nenhum, `BLOCKED: encaminhe a outro agente`. Testado com indisponibilidade **simulada** (DeepSeek fora → MiMo; todos fora → BLOCKED). O Maestro decide e recruta com o preset indicado.

## OpenRouter / NVIDIA Build (alternativas)
Catálogos públicos confirmam `nvidia/nemotron-3-ultra-550b-a55b` (NVIDIA trial) e `...:free` no OpenRouter (a variante sem `:free` **cobra**). NÃO VERIFICADO: a chave do OpenRouter está salva, mas o pedido sai sem cabeçalho de autenticação (`Missing Authentication header`); NVIDIA retorna 401 (sem chave). Nenhuma chamada paga foi feita.

## Privacidade
Nunca enviar código confidencial, dados pessoais ou industriais/PLC. Exceto DeepSeek (retenção zero), os modelos free podem usar prompts para melhorar o modelo.
