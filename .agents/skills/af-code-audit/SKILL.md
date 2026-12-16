---
name: af-code-audit
description: Audita código duplicado, morto, inalcançável, complexo, inseguro ou inconsistente com o contrato.
---

# af-code-audit

1. Leia SPEC, diff e limites da WP. Identifique linguagens, arquivos gerados e versões; confira ferramentas instaladas. Rode quality_gate plan, audit e examine relatório local. Nunca execute código de repositório desconhecido sem aprovação.
2. Execute linters/typecheck/dead-code/clones/security conforme trilha: Ruff, Vulture, ESLint, tsc, Knip, jscpd, Detekt, gitleaks/semgrep com regras locais revisadas. Use comando exato e saída; não instale ou envie código externamente.
3. Faça revisão de lógica: invariantes, transições, ramificações, validação, erros silenciados, concorrência, conversões, limites, timezone, null, autorização e contratos; compare com testes. Identifique código sem propósito demonstrado, não delete por métrica/heurística.
4. Classifique BLOCKER/HIGH/MEDIUM/LOW e falso positivo; cite arquivo/linha, reprodução, impacto, teste que deve falhar e correção mínima. Não faça autofix nem altere código como auditor.
5. Registre evidência distinta, gate e devolução ao Maestro. Não use PASS como garantia de ausência de bugs.

Regras comuns: AGENTS.md prevalece; não invente execução, use só ferramentas e ambientes autorizados. Em OT, offline e simulador isolado.
