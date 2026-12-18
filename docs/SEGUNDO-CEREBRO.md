# Integração opcional: Segundo Cérebro (vault Obsidian local)

Integração **opt-in por projeto** com uma base de conhecimento técnica local e privada. O vault nunca fica neste repositório; aqui só há o que é genérico e reutilizável.

- Skill `af-segundo-cerebro`; papéis `AF-CuradorConhecimento` e `AF-AuditorConhecimento`; partitura `09-segundo-cerebro`.
- `integrations/segundo-cerebro/`: taxonomia e esquema de metadados de exemplo, templates, scripts `sc` (validação, links, duplicidades, segredos, saúde, backup/restauração) e servidor MCP stdio somente leitura (sem rede, sem dependências), com testes e geradores sintéticos.
- Habilitação por projeto: `.factory/segundo-cerebro.json` com `"habilitado": true` (padrão ausente/false). Os agentes não carregam o vault no contexto: consultam por busca limitada (MCP `sc_*`).
- Confidencialidade: notas `confidencial`/`restrito` e frontmatter inválido nunca são retornados; sem envio a modelos gratuitos/externos.
- Escrita: somente propostas em `_REVISAO/`; promoção por curador e auditoria independente.
- Limitações e evidências: ver o relatório do vault (privado). Clientes MCP verificados: Claude Code (headless), Codex (exec) e cliente do SDK oficial; Cursor, Antigravity e OpenCode NÃO VERIFICADOS (procedimentos documentados).

## Cobertura (V11.1)
O vault inclui um registro de escopo `_GOVERNANCA/cobertura/cobertura.json` (v2: seções do prompt, áreas, fabricantes com famílias, tecnologias, tipos, organizações, com estado de verificação de nomes/fontes) e o comando `sc cobertura [--apply]`, que audita duplicidades e inconsistências e gera a Matriz Mestra e as lacunas. Exportado em `integrations/segundo-cerebro/` apenas como modelo genérico: os nomes são sementes de pesquisa, não fichas, e nenhum dado do vault privado acompanha. Medição por família usa o campo `familia` das notas `equipamento` e a tag `fab/<slug>`. Estados `site_inacessivel` e `divergente` significam verificação manual pendente.

## Cobertura P17–P23 (V11.2)
O registro de cobertura passou a incluir catálogo extensível com ids estáveis (`FAB|TEC|TIP|FER|SOL|ORG-XXXXXXXX`), ferramentas com domínio de uso e exigência de autorização (regras COB15–COB19), soluções de integração (tipo de nota `solucao`), áreas P17–P23 e 8 subcategorias aditivas. O export traz só o modelo genérico: nomes são sementes de pesquisa, ferramentas de segurança são apenas catalogadas (nada é instalado ou executado) e a classificação de domínio é auto-declarada — exige revisão humana do diff do registro. Não use o registro como lista de permissões de operação.
