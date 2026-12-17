---
name: af-budget
description: Administra cotas das contas Claude, Cursor, Antigravity e Codex com medidores reais e política conservadora.
---

# af-budget

1. Consulte anéis de uso do Maestri ou medidor oficial de cada conta, janela, reset e porcentagem usada. Nunca leia tokens/chaves ou presuma cotas.
2. Registre quota-set por janela na conta lógica confirmada. UNKNOWN/STALE/HOLD não iniciam WP; WARN sugere encurtar escopo. O controle não consulta fornecedor automaticamente.
3. Respeite limite inicial de quatro WPs concorrentes reservando líder; dois workers Claude quando OK, um em WARN; outras contas um; Codex reserva. Valide consumo e qualidade por missão; pause antes de exceder.
4. Não use troca de conta para contornar limites ou regras contratuais. Qualquer contratação adicional exige decisão humana.

Regras comuns: AGENTS.md prevalece; não invente execução, use apenas ferramentas e ambientes autorizados. Em projetos industriais, política offline estrita.

## V5
Haiku/Sonnet/Opus compartilham cota Claude Max; use presets, não novas contas. Cursor agent e Codex codex nativo; confirme CLI, conta e disponibilidade. Use route_task.py.

V9: use codex nativo, sem wrappers. codex-a padrão; codex-b desabilitado até confirmação de conta independente e readiness explícito. Nunca conte aliases como duas cotas.
