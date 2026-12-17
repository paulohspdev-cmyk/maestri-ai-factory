# V8 — design original, cores, fontes e QA visual

AF-Designer prepara a linguagem visual e interações; AF-Frontend/Android/IHM implementa os tokens reais; AF-QA/Cursor revisa capturas independentes e testa. Antigravity é preferencial para design e frontend, Cursor para revisão cruzada. Não copie interfaces proprietárias.

## Entregáveis do designer
- Objetivo, público, plataforma, fluxo e hierarquia, uma paleta semântica (surface, text, muted, primary, success, warning, error; estados nos temas usados).
- Tipografia: famílias, pesos, tamanhos, line-height, fallback, licenças/arquivos. Priorize fontes de sistema ou fontes licenciadas locais. Fonte nova exige origem e licença verificadas; não use fonte/asset sem autorização para redistribuição. Sem CDN obrigatório.
- Escala de espaçamento, grids, raios, ícones, componentes reutilizáveis; responsividade para viewports/dispositivos alvo; states normal/hover/focus/disabled/loading/vazio/erro, teclado, touch e feedback.
- Para IHM offline, requisitos visuais e convenções de fabricante/cliente definidos pelo engenheiro habilitado; nunca dependa apenas de cor para informação de estado. Dados fictícios; não inclua funções de segurança/controle físico.
- Guarde tokens efetivos em .factory/DESIGN-TOKENS.json (modelo DESIGN-TOKENS.example.json). Guarde decisões e screenshots em .factory/DESIGN-REPORT.md; inventário de assets/licenças e evidência.

## QA visual antes da entrega
1. Execute `python .factory/scripts/design_audit.py .factory/DESIGN-TOKENS.json` quando cores sRGB opacas declaradas. Auditor calcula contraste (WCAG 2.2 AA: texto normal 4,5:1, texto grande 3:1; componentes UI relevantes 3:1). Avalie tamanho e contexto real; não classifique texto incorretamente para passar. Gradiente/transparência/pixel não testado pelo script, precisa avaliação real. Referências [W3C contraste texto](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum) e [não textual](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast).
2. Web: Playwright navegação, screenshots nos viewports reais, estados, overflow, scroll, resize, formulários e erros de console; axe-core/Playwright para candidatos de acessibilidade; teste manual de teclado, foco visível, labels e leitor quando disponível. Lighthouse local para desempenho/acessibilidade/SEO se pertinente (não é prova de conformidade).
3. Android: emulador aprovado, dimensões, densidade, tamanho de fonte e controles de toque, rotacionar se aplicável, testar modo escuro se suportado; Android Lint. IHM: renderização do simulador offline, legibilidade, labels, estados fictícios e aprovação de domínio.
4. Compare screenshots com o design aprovado e confirme alinhamento, espaços, pesos, hierarquia, legibilidade, fontes carregadas/fallback, resolução de imagens, ausência de cortes/overlap, navegação e acessibilidade. Teste regressão visual em ambiente estável (viewport, browser, fonte, dados); revise diferenças, nunca aprove baseline às cegas.
5. Gate visual exige evidência real e revisão independente. PASS_DECLARED_PAIRS é só verificação de pares; não significa design aprovado ou WCAG completo. Se ausência de ferramenta bloqueia teste obrigatório, não invente evidência; Maestro decide plano.

Fontes oficiais: [Playwright accessibility](https://playwright.dev/docs/accessibility-testing), [Playwright trace](https://playwright.dev/docs/trace-viewer), [Lighthouse](https://developer.chrome.com/docs/lighthouse/overview), [Google Fonts FAQ/licenças](https://developers.google.com/fonts/faq).

Para registrar design-review PASS no gate, use --author diferente de --by, tokens efetivos válidos e evidência visual independente. Mudança nos tokens torna o resultado STALE automaticamente.
