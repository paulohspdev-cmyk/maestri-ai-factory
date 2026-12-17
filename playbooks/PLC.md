# Trilha PLC/CLP offline

## Equipe mínima sugerida
Maestro, PLC, QA e Revisor de domínio; OperadorWindows único quando GUI necessária.

O Maestro coordena por WP, assegura revisão independente, e usa no máximo quatro agentes ativos por onda, ajustando mediante medição de cotas. Produto fixa os critérios antes de autorizar código.

## Pré-requisitos obrigatórios
Fabricante, família e versão do software, descrição de requisitos não perigosos, cópia de projeto exclusivamente offline, modelo virtual/simulador isolado, dados sintéticos e revisão humana de domínio. Nunca conectar ao controlador, rede de campo ou processo físico.

## Etapas
1. Registre requisitos, limites funcionais, sinais fictícios e critérios de simulação. Se requisitos implicarem segurança funcional, intertravamentos, proteção ou equipamento físico, encaminhe a engenheiro habilitado e não implemente automação dessas funções.
2. Defina estrutura e interfaces do projeto para análise offline. Gere apenas código/projeto para os comportamentos autorizados, sem instruções de transferência, alteração online, acionamento, bypass ou comandos físicos.
3. Com IDE e licença confirmadas, opere cópia local via GUI sob política OT, compile offline e rode os cenários sintéticos no simulador isolado.
4. QA independente confere requisitos, compilação, comportamento simulado, erros e casos limite aprovados. Não confunda simulação com validação de campo.
5. Entregue projeto/fontes offline, documentação de interfaces fictícias, relatório de compilação/simulação, limitações e pendências para revisão profissional.

Aceite: compilação e testes em ambiente comprovadamente isolado, ou estado NÃO VERIFICADO. Nunca gerar autorização de uso em planta; nenhuma conexão ao PLC, energização ou transferência.

V8: tooling_plan.py --profile industrial-offline --include-optional; fabricante/versão/SDK e simulador isolado confirmados. Não instalar ferramentas web desnecessárias; sem PLC físico.
