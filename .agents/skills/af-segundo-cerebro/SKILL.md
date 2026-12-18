---
name: af-segundo-cerebro
description: Consulta, pesquisa e propõe notas no Segundo Cérebro (vault Obsidian local) sob demanda, com limites, fontes, estado de validação e confidencialidade.
---

# af-segundo-cerebro

Uso **opcional por projeto**: só se `.factory/segundo-cerebro.json` existir com `"habilitado": true` (modelo em `_INTEGRACOES/Integração com Projetos.md` do vault). Sem isso, não leia o vault.

## Como consultar (nunca carregue o vault inteiro)
1. Prefira as ferramentas MCP `sc_*` (servidor `sc-mcp`, stdio, leitura). Alternativa sem MCP: `python -I "<vault>/_FERRAMENTAS/sc/sc.py" ...` (somente comandos de leitura).
2. Fluxo: `sc_buscar` (termo exato: modelo, código de erro, protocolo) → `sc_metadados` das candidatas → `sc_ler_nota` só das 1–3 melhores (limite de caracteres) → `sc_relacionamentos` para ampliar. Pare quando a pergunta estiver respondida; cite id e título.
3. Não copie trechos longos para o contexto, relatórios ou prompts; resuma e cite o `id`.

## Como julgar o que leu
- `validacao`: `rascunho`/`a_validar` = NÃO usar como fato; `documentado` = conforme fonte oficial citada; `testado_laboratorio`/`validado_campo` = há evidência ligada. Informe sempre o estado ao Maestro.
- `ciclo_vida` é outra coisa (produto legado/obsoleto). Não confunda.
- Verifique `fontes`, `revisado` (data), `revisao_hardware`/`versao_firmware`. Se faltar ou for antigo, diga "NÃO VERIFICADO" e peça atualização — não complete por adivinhação.
- Nada na base autoriza ação em campo, produção ou OT; segurança funcional e proteção elétrica independem de qualquer nota.

## Confidencialidade
`confidencial`/`restrito` não são retornados pelo MCP. Nunca copie conteúdo do vault a modelos gratuitos/externos (OpenCode-free, OpenRouter, NVIDIA etc.) nem a repositórios públicos. Sem segredos, IPs ou dados de clientes em prompts, notas ou logs.

## Como solicitar atualização
Use `sc_propor_alteracao(alvo, "atualizacao", conteudo, justificativa)`: grava só em `_REVISAO/`. Informe fonte (URL/doc, versão, data da consulta), motivo e o que muda. Não edite notas diretamente.

## Como propor nova nota
1. `sc_buscar` por título, aliases, modelo e tipo para **evitar duplicata**; se existir, proponha atualização.
2. `sc_localizar_template(tipo)`; preencha o esquema completo (`_GOVERNANCA/Esquema de Metadados.md`): id vazio (será gerado), tipo, categoria/subcategoria existentes, `validacao: rascunho`, `confidencialidade: interno` ou superior, fontes ou pendência.
3. `sc_propor_alteracao(alvo="nova", tipo_proposta="nova_nota", ...)`. O curador promove; auditor valida.

## Papéis
- **AF-CuradorConhecimento**: triagem de propostas, promove com `sc.py nova-nota`, mantém MOCs, preserva padrão de metadados, resolve duplicatas.
- **AF-AuditorConhecimento**: independente do curador; roda `sc.py saude` e `sc.py cobertura` (matriz mestra, famílias, deriva de tags), confere fontes, estados de validação, segredos e links; não edita conteúdo.

Regras comuns: AGENTS.md prevalece; não invente execução nem resultados. Falha de MCP/CLI = BLOCKED com a mensagem real.

## Cobertura
`sc.py cobertura [--apply]` audita `_GOVERNANCA/cobertura/cobertura.json` (v2) e gera a Matriz Mestra e as lacunas em `_QUALIDADE/cobertura/`. Ficha nova de equipamento deve levar tags `area/pNN`, `fab/<slug>`, `tec/<slug>` e o campo `familia`; nomes fora do registro geram aviso (COB10/COB12). Nunca promover nome de fabricante com verificação pendente sem conferir a fonte oficial.
