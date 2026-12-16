---
name: af-web
description: Constrói SaaS ou site original com jornada vertical, testes de interface e contratos reais.
---

# af-web

1. Leia .factory/PLAYBOOK.md e SPEC. Defina estados UI, navegação, API e endpoints somente se aprovados.
2. Faça a primeira jornada funcional de ponta a ponta em ambiente local, com dados sintéticos. Ações reais devem alterar o estado esperado; simulações devem ser explícitas.
3. Valide build, testes, erros, acessibilidade, responsividade e console. Para SaaS, verifique persistência, auth e fronteiras entre usuários se aplicável.
4. Entregue comando de instalação/execução, artefatos, screenshots quando disponíveis e teste reproduzível. Sem deploy ou cobrança.

Regras comuns: AGENTS.md prevalece; não invente execução, use apenas ferramentas e ambientes autorizados. Em projetos industriais, política offline estrita.
