# Arquitetura do Segundo Cérebro

```
Obsidian (interface)  ──lê/escreve──▶  Vault <VAULT>  ◀──lê──  sc.py (CLI de manutenção, stdlib)
                                            ▲                                   │ relatórios → _QUALIDADE
                                            │ somente leitura filtrada          ▼
Agentes (Claude/Codex/…) ──stdio JSON-RPC──▶ sc_mcp.py ──propostas──▶ _REVISAO (única escrita)
                                            ▲
                            Git local (estrutura/scripts)  +  Backup ZIP versionado (<BACKUPS>)
```
- **Vault**: 33 categorias (numeração do mapa original), até 2 níveis; 9 áreas administrativas `_*`. Fonte de verdade da estrutura: `_GOVERNANCA/taxonomia.json`; do metadado: `esquema.json`.
- **Camadas de operação (ordem de preferência)**: arquivos/scripts → CLI oficial do Obsidian → MCP local → GUI (Windows MCP).
- **Metadados**: YAML de subconjunto estrito; id aleatório permanente; `validacao` (conteúdo) separada de `ciclo_vida` (produto); `confidencialidade` com falha fechada.
- **Interfaces**: Bases (`_INDICES`) para visões; MOCs para navegação; templates para criação padronizada.
- **MCP**: stdio, sem rede, sem dependências (decisão D1 em `Decisões MCP.md`); camada de segurança única `sc_nucleo.py` + `sc_winio.py`; ferramentas de leitura e proposta; auditoria JSONL sem conteúdo.
- **Integração com a fábrica**: opt-in por projeto; skill `af-segundo-cerebro`; papéis curador/auditor; partitura `09`.
- **Expansão** (OCR, RAG, vetores, Zotero…): ver `_INTEGRACOES/Plano de Expansão.md`; nada instalado.
