# Avaliação de Plugins (2026-12-17)

**Decisão da Fase 1: zero plugins comunitários instalados.** Tudo o que a base precisa agora é nativo (Obsidian 1.15.1 instalado). Plugins comunitários executam código com acesso ao cofre; só entram com decisão registrada (benefício comprovado, origem verificada no GitHub/registro oficial, versão fixada, revisão do código/permissões, remoção documentada).

## Nativos (habilitados — `.obsidian/core-plugins.json`)
| Recurso | Uso | Remoção |
|---|---|---|
| Bases | Visões pesquisáveis (`_INDICES/*.base`), funcionam vazias | desligar o plugin; os `.base` ficam como texto |
| Properties | Edição/validação visual do frontmatter | desligar |
| Templates | Inserir modelos de `_TEMPLATES` | desligar |
| Canvas | Mapas visuais (`01_MAPAS_DE_CONHECIMENTO/03_Grafos_e_Canvas`) | desligar |
| File Recovery | Snapshots locais (NÃO substitui backup) | desligar |
| Graph, Backlinks, Outgoing links, Tags, Bookmarks, Outline, Switcher, Palette, Page preview, Note composer | navegação | desligar |
| CLI oficial | Automação com o app aberto (Settings → Geral → Command line interface → Register CLI) | desativar no mesmo painel |

## Comunitários avaliados (nenhum instalado)
| Plugin | Parecer | Gatilho para adotar |
|---|---|---|
| Dataview | **Evitar.** Bases cobre as consultas; consultas Dataview criam dependência de plugin. Relatos de mantenimento reduzido (último release relatado 2025-04; sucessor Datacore) — NÃO VERIFICADO no repositório oficial | Necessidade de consulta que Bases não faça |
| Templater | Redundante por ora; `sc.py nova-nota` gera notas com id seguro. Executa JS: risco | Se precisar de lógica de template dentro do app |
| QuickAdd | Redundante com `nova-nota`/Templates | Captura rápida no Inbox |
| Tasks | Adiar; sem fluxo de tarefas nesta fase | Quando houver backlog de manutenção |
| Omnisearch | Candidato futuro: busca full-text/OCR local. Verificar política de dados (local) | Base grande (milhares de fichas) com busca nativa insuficiente |
| Excalidraw | Candidato futuro para diagramas (arquivos `.excalidraw.md`) | Primeiros diagramas manuais |
| Obsidian Git | **Não usar:** versionamento é feito por scripts/Git CLI; evitar auto-commit/push dentro do app | — |
| Tag Wrangler | Adiar | Reorganização massiva de tags |
| Zotero Integration | Plano futuro (ver `_INTEGRACOES/Plano de Expansão.md`); requer Zotero e consentimento | Fase de referências |

Versões dos plugins avaliados: NÃO VERIFICADAS (fontes secundárias; conferir no GitHub antes de qualquer instalação).
