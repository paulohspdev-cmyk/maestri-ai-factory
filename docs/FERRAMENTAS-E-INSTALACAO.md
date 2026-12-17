# V8 — instalação orientada a necessidades, MCPs e ferramentas de engenharia

O Maestro é responsável pelo resultado de instalação, não por entregar uma lista e pedir ao proprietário que instale cada pacote. O AF-Instalador identifica ferramentas já disponíveis, lê documentação oficial, prepara plano, pede ao Maestro uma aprovação agrupada quando necessária e executa os passos autorizados, incluindo downloads/instalação/configuração locais e smoke. Nunca instala tudo por padrão, compra, eleva privilégios, altera sistema global ou simula aprovações.

## 1. Inventário e plano
Na raiz do kit: `python scripts/tooling_plan.py --profile bootstrap --include-optional`.
No projeto gerado: `python .factory/scripts/tooling_plan.py --profile web-js --profile typescript --include-optional`.
Selecione conforme stack real: static-site, web-js, typescript, python, android, ihm-ui (somente IHM), industrial-offline (IHM/PLC). Combine perfis quando necessário. O catálogo config/tooling-catalog.json guarda fontes, indicação de prioridade, probes, receitas e smoke; DETECTED_UNVERIFIED é apenas presença; MISSING_CANDIDATE é opção não detectada; VERIFY_CAPABILITY exige confirmação real. Nenhuma dessas etiquetas é READY. Alternativas (Vitest/Jest, mypy/Pyright, CLI/MCP) não devem ser instaladas juntas sem motivo.

1. AF-Instalador roda inventário de CLI, tooling_plan e quality_gate plan; verifica versões e capacidades com comandos locais/documentação oficial.
2. Escolhe conjunto mínimo que cobre os checks e requisitos. Reutiliza binários já funcionais, .venv e dependências de dev; resolve versões exatas, revisa lockfiles, origem, licença, efeitos de instalação e telemetria; prepara backup/rollback. Não usa @latest, URL aleatória, pipe de script remoto, bypass de segurança ou comandos com placeholders literalmente.
3. Escreve PLANO-FERRAMENTAS.md com itens existentes/faltantes, versões, fontes, comandos, testes, riscos, escopo e rollback. Maestro solicita aprovação única agrupada do que realmente requer instalação/download/configuração, conforme autorização. Se já autorizado especificamente, não pergunta outra vez.
4. AF-Instalador executa passos referentes a itens aprovados, preferindo versões fixadas no projeto e instalação não global. Confirma código de saída, versão e smoke do recurso real (não apenas caminho no PATH). Se falhar, corrige no escopo ou registra BLOCKED. Atualiza plano/lock/reports; não passa ferramenta inexistente.
5. QA executa checks reais e registra evidência no quality gate; Maestro retoma construção. Se projeto mudar, refaça apenas itens que faltam.

## 2. MCPs por caso
- **Windows MCP:** procedimento em [WINDOWS-MCP.md](WINDOWS-MCP.md), instale pré-requisitos uv/uvx e pacote revisado apenas se necessário; registre stdio no Claude Haiku operador (ou substituto comprovado), não em todos os agentes. Antes, compare API/CLI nativas, export/import e UIA conforme [AUTOMACAO-WINDOWS.md](AUTOMACAO-WINDOWS.md).
- **Playwright MCP** ([Microsoft](https://github.com/microsoft/playwright-mcp)): opção quando navegador interativo controlado pelo agente for necessário; testes determinísticos por Playwright direto em primeiro lugar.
- **Chrome DevTools MCP** ([Chrome](https://github.com/ChromeDevTools/chrome-devtools-mcp)): opção para console, rede e desempenho. Browser descartável/localhost, não sessão pessoal, sem credenciais e sem enviar conteúdo externo. Se captura/telemetria não for aceitável, use ferramentas locais.
- Em todos: consulte configuração oficial real da CLI instalada, confirme versão e flags, fixe versão revisada no comando, não abra porta pública, confirme `mcp list`/ferramentas no cliente e smoke. Não configure MCP redundante ou de origem desconhecida. Se a ferramenta integrada já atende, não instale outra.

## 3. Cobertura
Código: lint, tipagem, código morto, clones, complexidade, testes, cobertura, segurança, build, regressão. Web: Playwright, axe, Lighthouse, trace de erros, rede, screenshots; carga k6 apenas em localhost. Android: lint, detekt conforme projeto, tests/Gradle, emulador e logs. Python: Ruff, pytest, coverage, Vulture, mypy quando aplicável. IHM/PLC: teste isolado e compilação/exportação oficial offline. Nenhuma ferramenta prova ausência de bugs; consulte QUALIDADE-DE-CODIGO e DESIGN-E-UX.

A implementação automática da Factory é um plano/contrato de comportamento e inventário somente leitura; a instalação de fato é executada pelo agente local autorizado, não pelo script de planejamento. Requer acesso e suporte do host/CLI.
