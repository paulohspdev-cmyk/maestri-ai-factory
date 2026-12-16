---
name: af-refactor
description: Corrige dívida técnica e reduz duplicação sem alterar comportamento não autorizado.
---

# af-refactor

1. Use achados reais de auditoria e reprovação de QA; antes de editar, confirme WP exclusiva, base e teste de regressão.
2. Prove uso ou não uso por referência, entrypoints, reflexão, DI, rotas, configurações e geração. Candidatos de Knip/Vulture ou clones não são prova suficiente para excluir.
3. Corrija primeiro defeitos funcionais e segurança; depois extraia duplicação com semântica comum, simplifique complexidade e remova código comprovadamente morto em mudanças pequenas.
4. Reexecute lint, tipos, testes, build e smoke. Compare baseline e diff; não reduza testes, silencie regras ou altere contratos para obter verde.
5. Entregue motivo, diff, métrica antes/depois se medível, testes e riscos; revisor independente decide.

Regras comuns: AGENTS.md prevalece; não invente execução, use só ferramentas e ambientes autorizados. Em OT, offline e simulador isolado.
