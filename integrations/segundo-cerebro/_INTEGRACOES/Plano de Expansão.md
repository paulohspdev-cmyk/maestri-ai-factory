# Plano de Expansão (somente interfaces e planos; nada instalado)

| Extensão | Interface preparada | Pré-requisito | Gatilho |
|---|---|---|---|
| OCR | `_ANEXOS` + nota `manual` com hash; saída `.md` em `_REVISAO` | OCR local autorizado (offline) | primeiro lote de PDFs digitalizados |
| Indexação de PDFs | tabela `manifesto-anexos.json` gerada por `sc.py anexos` | idem | > 200 PDFs |
| Pesquisa semântica / RAG | `sc_buscar` com backend plugável; índice em `_FERRAMENTAS/indice/` (gitignored) | modelo local; sem envio externo | busca textual insuficiente |
| Banco vetorial | arquivo local (SQLite+extensão ou equivalente), reconstruível a partir do vault | decisão de custo/RAM | RAG aprovado |
| Zotero | notas `fonte` com `zotero_key` opcional | Zotero local | fase de referências |
| Catálogos/extração de manuais | proposta estruturada em `_REVISAO` com `fontes` obrigatórias | revisão humana | alimentação autorizada |
| Indexação de códigos | tipo `codigo` + hash do arquivo em `26_CODIGOS_E_SCRIPTS` | — | primeiros códigos |
| Mermaid/Excalidraw | blocos Mermaid nativos; Excalidraw via plugin só após decisão | — | primeiros diagramas |
| Calculadoras | tipo `calculadora` com testes sintéticos | validação por norma | — |
| Exportação MD/PDF/CSV/JSON | `sc.py exportar` (futuro): CSV/JSON a partir do frontmatter, sem confidenciais por padrão | — | necessidade |

Regras: tudo local, reconstruível, sem embeddings nesta fase, nada de dados confidenciais em índices exportáveis.
