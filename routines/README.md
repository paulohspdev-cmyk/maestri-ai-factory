# Rotinas do Maestri — catálogo revisável

O [Maestri permite enviar prompts em intervalos](https://www.themaestri.app/en/docs/routines), inclusive encadear mensagens com `&&` em linha própria. Uma nova rotina pode começar ao salvar. O schema de importação não é confirmado, portanto entregamos [catalog.json](catalog.json) como fonte para configuração manual, não um artefato nativo.

1. Teste comunicação e projeto piloto antes de ativar rotinas.
2. Abra Arquivo → Rotinas (ou o menu equivalente de sua versão), Nova Rotina; copie um prompt, selecione terminal real do papel e configure o intervalo.
3. Comece somente com heartbeat (45 minutos), mantendo as outras desligadas. Meça consumo real e certifique-se de que não interrompe um agente ocupado (use um terminal de monitoramento separado se necessário).
4. Ative cada outra só após autorização e medição. Pause todas no encerramento, bloqueio, cota alta ou antes de o usuário deixar a máquina.
5. Nenhuma rotina inclui instalação, deploy, alterações de Git, login/credenciais, gastos ou operações industriais.

O catálogo é copiado aos projetos gerados. As rotinas são instruções read-only por padrão, não um daemon; não ficam em execução por instalar o kit.