# Trilha IHM offline

## Equipe mínima sugerida
Maestro, IHM, OperadorWindows (se GUI), QA/Revisor com conhecimento do fabricante.

O Maestro coordena por WP, assegura revisão independente, e usa no máximo quatro agentes ativos por onda, ajustando mediante medição de cotas. Produto fixa os critérios antes de autorizar código.

## Pré-requisitos
Fabricante e versão do editor/simulador, cópia offline isolada, resolução da tela, objetivo, mapa de tags integralmente sintético, estados e unidades aprovados. Leia política OT do kit. Nunca conecte rede industrial ou abra/altere projeto de produção.

## Etapas
1. Definir páginas, navegação, legibilidade, status e alarmes simulados. Não inventar controles, limites, ações físicas ou dados reais.
2. Criar protótipo original local e, se editor/licença estiverem disponíveis, implementar projeto nativo exclusivamente offline.
3. Operador Windows confirma janela e modo offline; um único operador, snapshot antes/depois, teste com tags fictícias.
4. QA revisa correspondência de tags/estados/unidades, navegação, mensagens de falha simulada e legibilidade. Capture telas e relatório do simulador.
5. Entregue fonte/export, mapa sintético, screenshots, versão do software e limitações. Protótipo web não é projeto nativo: distinguir claramente.

Aceite: arquivo editável offline e evidência do simulador quando viável. Ausência de editor/simulador implica NÃO VERIFICADO; nenhum vínculo a I/O real, transferência ou comissionamento.

V8: use af-tooling para escolher ferramentas mínimas por stack e instalar somente com autorização agrupada; use af-design-system, DESIGN-E-UX.md, tokens reais, design_audit.py e DESIGN-REPORT.md. Gate visual obrigatório; IHM selecione industrial-offline + ihm-ui e apenas simulador offline.
