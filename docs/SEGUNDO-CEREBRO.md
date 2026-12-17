# Integração opcional: Segundo Cérebro (vault Obsidian local)

Integração **opt-in por projeto** com uma base de conhecimento técnica local e privada. O vault nunca fica neste repositório; aqui só há o que é genérico e reutilizável.

- Skill `af-segundo-cerebro`; papéis `AF-CuradorConhecimento` e `AF-AuditorConhecimento`; partitura `09-segundo-cerebro`.
- `integrations/segundo-cerebro/`: taxonomia e esquema de metadados de exemplo, templates, scripts `sc` (validação, links, duplicidades, segredos, saúde, backup/restauração) e servidor MCP stdio somente leitura (sem rede, sem dependências), com testes e geradores sintéticos.
- Habilitação por projeto: `.factory/segundo-cerebro.json` com `"habilitado": true` (padrão ausente/false). Os agentes não carregam o vault no contexto: consultam por busca limitada (MCP `sc_*`).
- Confidencialidade: notas `confidencial`/`restrito` e frontmatter inválido nunca são retornados; sem envio a modelos gratuitos/externos.
- Escrita: somente propostas em `_REVISAO/`; promoção por curador e auditoria independente.
- Limitações e evidências: ver o relatório do vault (privado). Clientes MCP verificados: Claude Code (headless), Codex (exec) e cliente do SDK oficial; Cursor, Antigravity e OpenCode NÃO VERIFICADOS (procedimentos documentados).
