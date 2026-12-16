---
name: af-plc-offline
description: Trata projetos PLC/CLP exclusivamente offline para requisitos não perigosos e simulação isolada.
---

# af-plc-offline

1. Confirme fabricante/família/versão, cópia local isolada, simulador, requisitos autorizados e sinais fictícios. Leia .factory/docs/SEGURANCA-OT.md.
2. Trabalhe apenas no software offline e em interfaces de teste aprovadas. Encaminhe requisitos de segurança funcional, intertravamento e proteção ao engenheiro habilitado sem desenvolver essas funções.
3. Compile e teste em simulador isolado quando disponível, guarde resultados e cenários sintéticos. Sem conexão, download/transferência, online, alteração de segurança ou atuação física.
4. Entregue fonte/projeto offline, relatório e limitações; marque NÃO VERIFICADO se faltar compilação/simulação.

Regras comuns: AGENTS.md prevalece; não invente execução, use apenas ferramentas e ambientes autorizados. Em projetos industriais, política offline estrita.
