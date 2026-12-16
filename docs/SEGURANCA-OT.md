# Segurança industrial: limites obrigatórios

Software de PLC/CLP e IHM pode afetar pessoas, equipamentos e processos. Este kit se restringe à engenharia offline, dados sintéticos e simuladores isolados. Referência: [NIST SP 800-82 Rev. 3 – Guide to OT Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final), que aborda requisitos próprios de disponibilidade, confiabilidade, segurança e proteção física em OT; não é certificação de conformidade.

## Antes de começar
- Responsável humano identifica fabricante, modelo, firmware, IDE/version/licença, arquivos de projeto offline, referência funcional, lista I/O e simbologia de tags (sanitizadas), simulador, requisitos de operação, falhas e aceite, escopo delimitado.
- Backup/export original imutável, cópia do laboratório segregada, sem conexão de hardware ou rede de produção, dados e endereços sintéticos, revisão de riscos pelo profissional responsável.
- Sem dados suficientes: só conceito interativo/mock e perguntas. Não supor endereços, limites, calibrações, condições de segurança nem intertravamentos.

## Durante
- Não criar/modificar lógica de segurança funcional, E-stop, permissivos/proteções, intertravamentos de segurança, limites críticos, proteções de motor, fire/gas etc. O responsável humano apropriado mantém essas decisões. Nunca bypass de proteção.
- Sem conectar online, upload/download ao equipamento real, force de entrada/saída, change mode Run/Stop, escrita de tags reais, alteração de firmware, ativação de atuadores, credenciais ou acesso remoto industrial.
- HMI: comandos somente em mock/simulador desconectado, claramente marcados como simulação. Estados de comunicação perdida/alarme só sintéticos, compatíveis com especificação revisada.
- Windows MCP somente com lease única, desktop isolado, estado verificado e parada em prompts inesperados. Não automatizar ações físicas.

## Gates e entrega
1. Revisão da especificação e mapa de I/O **simulado**.
2. Compile/validação na versão do ambiente offline; se indisponível, marcar NÃO VERIFICADO.
3. Teste comportamental em simulador: condições nominais, erro, reinício, comunicação perdida e casos limite só conforme especificação humana; sem instruir hardware.
4. Revisor independente confere diff/export, rastreabilidade de requisitos e relatório de falhas.
5. Pacote offline (projeto exportado, mapa de tags, evidências, versão, backups e changelog). Status PRONTO PARA REVISÃO DE ENGENHARIA, jamais aprovado para energização.
6. Qualquer comissionamento real requer procedimento separado, responsável qualificado, análise de risco, revisão de mudanças, autorização e testes de aceitação aplicáveis. Não é tarefa deste kit.
