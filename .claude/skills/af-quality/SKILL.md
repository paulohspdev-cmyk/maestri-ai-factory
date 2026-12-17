---
name: af-quality
description: Faz QA independente, revisão de código e gate de aceitação com evidência real.
---

# af-quality

1. Leia SPEC e diff da base. Não teste sua própria implementação como revisor.
2. Defina cenários positivos, negativos e regressão mapeados aos requisitos; execute no ambiente autorizado e registre versão/comando/saída.
3. Revise corretude, segurança, acessibilidade conforme aplicável, limites e problemas por arquivo/linha. Distinga bloqueador, sugestão e não verificado.
4. Registre evidência independente em arquivo distinto e use review no factoryctl com agente/conta diferentes do autor; não aprove se teste obrigatório falhou. Não modifique o código que está revisando.

Regras comuns: AGENTS.md prevalece; não invente execução, use apenas ferramentas e ambientes autorizados. Em projetos industriais, política offline estrita.

V8: em interfaces use af-design-system, design_audit.py e DESIGN-REPORT.md; valide visual real e acessibilidade conforme stack.
