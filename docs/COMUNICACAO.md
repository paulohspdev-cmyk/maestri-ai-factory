# Comunicação econômica e trabalho orientado a resultados — V7

**O Maestro é o canal de comando.** O objetivo é produzir, não conversar. Trabalhadores não iniciam conversas entre si, não solicitam tarefas a outros agentes e não formam subequipes. Exceção: handoff técnico específico autorizado pelo Maestro, em uma mensagem objetiva; o resultado volta ao Maestro. Nenhum agente pergunta ao proprietário diretamente. Prompts reais de licença, autenticação ou autorização continuam válidos.

## Eventos mínimos
- Maestro delega uma WP com ID, arquivos, dependências, entregável, aceite, teste e limite. A WP e o contrato em disco são a fonte da verdade.
- Worker responde ACK **uma vez**, com ID e confirmação ou bloqueio real; depois começa a trabalhar, não espera por um segundo OK técnico.
- Worker não anuncia cada comando, etapa ou pensamento; não manda saudações, elogios, agradecimentos, status repetido, longos logs nem respostas a ACK. Registre andamento nos arquivos da WP/checkpoints existentes, não em mensagens contínuas.
- Mensagem só por resultado, bloqueio concreto, mudança relevante, risco ou pedido de decisão. Maestro acompanha mudanças de estado e consulta quando necessário, sem polling contínuo.
- Retorno objetivo, normalmente até 5 linhas ou 100 palavras. Se detalhes adicionais forem necessários, use nota/arquivo de evidência e cite o caminho. Não omita erro ou risco crítico por economia.
- Para dúvidas técnicas reversíveis, decida dentro da WP; somente bloqueio real vai ao Maestro. Maestro resolve ou agrupa perguntas humanas indispensáveis. Não repita pedido de autorização pendente.
- O Maestro não retransmite conversa inteira; encaminha somente o contexto necessário, atualiza TASKS/SPEC/DECISIONS e entrega um resumo por marco relevante. Logs, diffs, screenshots e resultados completos ficam em arquivos autorizados, sem segredos.

## Formatos
```text
ACK WP-012 | escopo entendido; iniciando
RESULT WP-012 | READY_FOR_REVIEW | arquivos: src/app.py | teste: PASS | evidência: .factory/evidence/WP-012.md
BLOCKED WP-012 | SDK ausente | próxima ação: confirmar caminho | evidência: .factory/evidence/WP-012.md
DECISION_REQUEST WP-012 | fato: ... | opções: A/B | recomendo A: ... | humano: não/sim (motivo)
```

READY_FOR_REVIEW significa trabalho submetido, não aprovação. DONE é somente após revisão independente e critérios satisfeitos. Use FAIL quando teste falha e informe evidência. Não escreva no arquivo de outro worker; Maestro é dono do índice/quadro compartilhado. Notas por WP podem usar diretório .factory/evidence/ criado no projeto autorizado; guarde somente o necessário.

Este é um protocolo de comportamento incorporado aos prompts e partituras, não uma garantia de filtragem das mensagens pela aplicação. Valide com o smoke: uma ordem, um ACK, um resultado; nenhum diálogo lateral.
