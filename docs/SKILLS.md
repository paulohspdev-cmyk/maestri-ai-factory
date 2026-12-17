# Biblioteca de skills reutilizáveis

As skills são instruções em pastas `SKILL.md`, independentes dos papéis do canvas. Papel determina responsabilidade; skill ensina procedimento específico. Os dois diretórios são cópias idênticas, verificadas nos testes.

- `.claude/skills/`: Claude Code.
- `.agents/skills/`: Codex e Antigravity conforme suas versões atuais.
- Referências: [CLI OpenAI](https://developers.openai.com/api/reference/cli), [Antigravity Skills](https://antigravity.google/docs/skills/), [Maestri conexões](https://www.themaestri.app/pt-br/docs/connections).

O gerador de projeto instala as skills no projeto, nunca globalmente. Não sobrescreve skills externas. A ativação automática depende da CLI e versão: peça ao terminal para listar/ler a skill pelo nome se necessário. Não substitua a skill de comunicação que o Maestri instala.

| Skill | Uso |
|---|---|
| `af-maestro` | Orquestra uma missão Maestri com equipe real, contrato, controle de cotas e gates verificáveis. |
| `af-spec` | Converte ideia ou briefing de produto em contrato testável e arquitetura mínima. |
| `af-wp` | Executa uma work package isolada com contrato e handoff verificável. |
| `af-web` | Constrói SaaS ou site original com jornada vertical, testes de interface e contratos reais. |
| `af-android` | Desenvolve app Android original com build debug e validação no emulador. |
| `af-ihm-offline` | Desenvolve IHM exclusivamente offline, com tags fictícias e testes em simulador isolado. |
| `af-plc-offline` | Trata projetos PLC/CLP exclusivamente offline para requisitos não perigosos e simulação isolada. |
| `af-windows-gui` | Verifica e utiliza Windows MCP ou Computer Use em GUI local autorizada, com um operador por vez. |
| `af-quality` | Faz QA independente, revisão de código e gate de aceitação com evidência real. |
| `af-release` | Prepara entrega reproduzível sem publicação automática. |
| `af-memory` | Recupera estado de projeto e registra decisões, bloqueios e handoffs persistentes. |
| `af-budget` | Administra cotas das contas Claude, Codex e Antigravity com medidores reais e política conservadora. |

As skills não instalam ferramentas, não carregam segredos, nem dão permissão adicional. O Maestro deve validar presets e ferramentas.
## Qualidade ampliada (V4)
| Skill | Uso |
|---|---|
| `af-code-audit` | Audita código duplicado, morto, inalcançável, complexo, inseguro ou inconsistente com o contrato. |
| `af-test-engineer` | Cria testes que detectam erros de lógica, regressões e comportamentos incorretos. |
| `af-refactor` | Corrige dívida técnica e reduz duplicação sem alterar comportamento não autorizado. |
| `af-cursor` | Integra Cursor ou Grok Build ao Maestri por terminal e valida comunicação e uso. |

## V5 — preparação, roteamento e Windows rápido
- `af-bootstrap`: Prepara a Factory a partir de um só terminal Maestro, verifica CLIs, presets, MCPs, skills e comunicação.
- `af-routing`: Escolhe modelo e terminal com menor custo adequado à WP, considera quota e escalada.
- `af-windows-fast`: Seleciona caminho de automação Windows mais eficiente e reproduzível, com teste e isolamento.

## V8
- af-tooling: seleção e instalação local autorizada de ferramentas/MCP por stack, versões, rollback e smoke.
- af-design-system: tokens, cores, fontes, layout, acessibilidade, QA visual real.

## Segundo Cérebro (opcional)
| Skill | Uso |
|---|---|
| `af-segundo-cerebro` | Consulta, pesquisa e proposta de notas no vault Obsidian local, com limites, fontes, estado de validação e confidencialidade. Só em projetos com a integração habilitada. |
