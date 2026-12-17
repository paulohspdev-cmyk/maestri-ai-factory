# Plano de Backup e Restauração

| Camada | Mecanismo | Cobre | Limite |
|---|---|---|---|
| 1 | Git local (`.git`) | estrutura, notas, scripts, templates | não inclui `_ANEXOS` nem `.obsidian` de sessão; sem remoto |
| 2 | File Recovery (Obsidian) | versões recentes de notas | não é backup; some com o cofre |
| 3 | `sc.py backup` | ZIP completo versionado + `.sha256` + manifesto, em `<BACKUPS>` | mesmo disco físico? ver abaixo |
| 4 | Cópia externa (recomendado, manual) | copiar o ZIP para outra mídia/pasta fora do PC | depende do proprietário |

- Frequência: após cada lote de alimentação e semanalmente.
- Retenção padrão: 12 versões semanais + 6 mensais (configurável). Nunca apagar automaticamente a última versão verificada.
- Verificação: `sc.py restaurar-teste` extrai em pasta descartável, confere hashes e roda `estrutura` + `metadados`.
- Restauração real: extrair o ZIP para pasta nova, rodar `restaurar-teste` nela, só então substituir.
- Limitação: D: e `D:\Backups` compartilham disco; falha física perde ambos até haver cópia externa (item 4).

## Integridade: o que o SHA-256 prova (e o que não prova)
- O `.sha256` ao lado do ZIP e o `MANIFEST.json` dentro dele detectam **corrupção acidental** (bit rot, cópia truncada, disco com defeito). **Não detectam adulteração**: quem controla ZIP, `.sha256` e manifesto pode regenerar os três de forma autoconsistente.
- Canal independente (G-08): cada `sc.py backup` acrescenta uma linha ao registro **append-only** `_QUALIDADE/backups.jsonl` (data, nome do ZIP, sha256, contagens). `sc.py restaurar-teste` confere o ZIP contra esse registro; se o hash divergir, falha.
- Para blindar de verdade, guarde o sha256 impresso pelo backup **fora do PC** (papel, e-mail para si mesmo, outro dispositivo) e informe na restauração: `sc.py restaurar-teste --zip ARQ.zip --hash-esperado <sha256>`. O registro no próprio vault também é local: protege contra erro, não contra quem tem acesso total ao disco.
- Proteção contra ZIP malicioso/corrompido (G-07): antes de extrair, `restaurar-teste` valida nº de entradas (padrão 200 000), total descomprimido (16 GiB) e razão de compressão (200:1) e extrai em streaming contando bytes reais; limites ajustáveis com `--max-entradas`, `--max-bytes`, `--max-razao`. A extração acontece sempre em pasta descartável.
- Ids (G-10): `sc.py newid TIPO` só mostra prévia; a reserva (irreversível, nunca reutilizada) exige `--apply`.

### Rodada 2 (N-G16 / N-G17)
- **Conjunto exato:** antes de extrair, `restaurar-teste` exige que as entradas do ZIP sejam exatamente os arquivos e diretórios do `MANIFEST.json` (rejeita extras, ausentes, duplicadas e tamanho divergente). O ataque "arquivo extra + hashes recalculados" falha aqui, mesmo com ZIP, `.sha256` e registros coerentes.
- **Ordem de segurança:** limites (entradas, bytes, razão) → conjunto exato → extração em streaming com CRC verificado no fluxo limitado; não existe mais `testzip()` integral prévio.
- **Dois registros que precisam concordar:** `_QUALIDADE/backups.jsonl` (vault) e `registro-hashes.jsonl` na pasta dos backups (`<BACKUPS>\`, fora do vault; `--registro-externo` para outro caminho). Hash ausente em qualquer um, ou discordância, é **erro** — a menos que `--hash-esperado` seja informado (aí a ausência vira aviso).
- **Limite honesto:** quem controla o vault, a pasta de backups **e** reescreve manifesto + ZIP + os dois registros ainda forja um conjunto consistente. Só um canal realmente independente — hash guardado offline/assinado fora do PC, passado em `--hash-esperado` — impede adulteração coordenada.

### Rodada 3 — modelo de ameaça e passo operacional (N-G21 / N-G17)
**Modelo de ameaça.** Contra *corrupção acidental* (disco, cópia truncada, bit rot) o conjunto ZIP + `.sha256` + manifesto + registros basta. Contra um **atacante com escrita simultânea no vault e na pasta de backups** nada dentro da máquina ajuda: ele regenera ZIP, manifesto, `.sha256` e os dois registros de forma consistente. Esse risco é **aceito com mitigação**: só um canal independente (hash guardado fora da máquina) o elimina.

**Passo operacional após cada `sc.py backup`:**
1. O comando imprime em destaque `GUARDE FORA DA MAQUINA (papel, outro PC, cofre): sha256 <hash>  <zip>` e grava a mesma instrução na linha de `_QUALIDADE/backups.jsonl` (campo `guardar_fora`).
2. Copie esse hash para **fora da máquina e da pasta de backups**: papel, e-mail para si, gerenciador de senhas/cofre, outro PC. (Para vários backups, uma cópia do `registro-hashes.jsonl` em pendrive também serve: `--registro-externo E:\hashes.jsonl`.)
3. Na restauração, informe o hash guardado: `sc.py restaurar-teste --zip ARQ.zip --hash-esperado <hash>`.

**O que o `restaurar-teste` informa:**
- Sem `--hash-esperado` e sem `--registro-externo`: **AVISO** "só detecta corrupção acidental; não autentica o backup" (exit code continua 0) e o resumo diz `autenticidade: NAO VERIFICADA`.
- Com `--hash-esperado` correto: `autenticidade: confirmada pelo hash informado`. Com `--registro-externo <caminho>` apontando para arquivo em mídia/pasta independente e concordante: `autenticidade: confirmada pelo registro externo informado`.
- Hash informado errado, ou registros que discordam: erro (exit 1).

