# Relatório de engenharia de qualidade
- Versão/commit e escopo:
- Auditor / autor / revisor / contas lógicas:
- Perfil(s) e configuração de ferramentas:
- Requisitos SPEC:
- Evidências e testes reproduzíveis:

| ID | Categoria | Severidade | Arquivo/linha | Suspeito/confirmado/falso positivo | Reprodução/impacto | Correção/teste | Estado |
|---|---|---|---|---|---|---|---|

## Checklist de investigação
- Sintaxe, compilação, contratos de tipos, interfaces, entradas/saídas.
- Clones, abstrações erradas, código sem referência, entrypoints dinâmicos, bibliotecas e dependências.
- Lógica do domínio, invariantes, condições contraditórias, estados impossíveis, branches inalcançáveis, casos limite.
- Tratamento de exceções, logs úteis e sanitizados, timeout, cancelamento, concorrência e recursos.
- Dados e autorização, segredos, injeção, validação de entrada, dependências e licenças.
- Métricas de complexidade, desempenho medido, acessibilidade, UX, responsividade, testes frágeis.
- Testes de regressão antes/depois, assertions, cobertura de ramos, integração real e mutação quando aplicável.
- Em OT: somente editor offline, tags fictícias, simulador isolado; nenhuma operação física.

## Gate
- Checks aprovados:
- Checks falhos, bloqueados, não executados:
- Falsos positivos justificados:
- Riscos remanescentes e próximos passos:
- Revisor independente e evidência:
- Estado READY_FOR_REVIEW / FAIL / BLOCKED. Não equivale a autorização de publicação.