# Autonomia ampla no projeto, decisões centralizadas no Maestro

O proprietário quer não responder perguntas constantes. Operadores e construtores trabalham autonomamente em tarefas reversíveis e aprovadas. **Só o Maestro consolida perguntas de negócio e autorizações humanas.** Uma permissão exigida pela CLI/OS não é pergunta de negócio; se não puder ser tratada no escopo autorizado, o trabalhador relata bloqueio ao Maestro; o dono ainda precisa aprovar quando a ferramenta exigir. Nenhum agente se faz passar pelo usuário.

## Política
| Classe | Trabalho | Quem decide |
|---|---|---|
| VERDE | ler documentação pública, arquivos do projeto, criar/editar dentro da WP, rodar testes locais autorizados, compilar localmente, criar backups locais, escolher nomenclatura e refatoração sem quebra de contrato | trabalhador decide e registra quando material |
| AMARELO | conflito de requisitos, mudança de arquitetura/API, dependência nova, escolha de modelo premium, reatribuição, risco de regressão, uso GUI não comprovado | Maestro decide opções dentro do escopo e orçamento; escala quando realmente necessária autorização |
| VERMELHO | login/credenciais/licença, instalar software/alterar configurações globais, elevar privilégio, acessar outros diretórios/dados privados, tráfego externo sensível, gastos, publicar/merge/push/deploy, ações destrutivas, operação física/industrial | proprietário autoriza explícita e especificamente; não contornar. OT físico e funções de segurança fora desta fábrica |

Conceda pleno trabalho no diretório isolado aprovado (worktree, VM ou sandbox) e ferramentas necessárias, **não** acesso irrestrito a todo Windows, contas ou equipamentos. Não habilite bypass global, não desative sandbox; não use flags de skip-permissions. Configuração de confiança restrita a projetos e ferramentas revisadas. No Claude, consideramos acceptEdits para arquivos e auto mode onde disponível e comprovado; regras granulares para comandos revisados. No Codex workspace-write e on-request, com revisão automática de aprovação se suportada (ver ajuda, sem usar em conjunto com flags conflitantes). No Antigravity auto mode dentro do sandbox ou accept-edits, permissões granulares. Cursor: ver ajuda da versão instalada, manter contenção. O Windows MCP/Computer Use exige controle separado, um operador por vez em VM/sessão dedicada quando possível; não expor ferramenta indiscriminadamente a todos os agentes.

## Canal de decisão
Trabalhador: tente solução reversível, consulte SPEC/docs, se necessário envie ao Maestro via maestri ask (nome real) no formato:
```text
DECISION_REQUEST WP-...
Fato observável:
Problema/risco:
Alternativas A/B:
Recomendação e motivo:
Existe ação que exige humano? sim/não, qual:
Trabalho independente que continua:
```
Maestro: avalie contexto e decida A/B dentro do contrato; registre em DECISIONS.md/memória. Se envolver humano, agregue questões relacionadas ao fim da onda e envie pergunta objetiva com opção recomendada e consequência. Emergência/risco irreversível: interromper imediatamente. Nunca solicite aos workers que ignorem prompts reais do fornecedor, licença, segurança ou aprovação do sistema. Se UI pedir confirmação ao trabalhador, ele não aceita pelo proprietário: aguarde o Maestro coordenar aprovação na interface apropriada.

## Contexto econômico
WP deve conter objetivo, escopo, arquivos, dependências, critério, teste exato, contexto essencial e limite. Reporte saída curta e caminhos de logs, não cole centenas de linhas/snapshots no chat. Use arquivo como fonte; combine consultas ao invés de polling. O Maestro recebe evidência resumida e perguntas em lote. Nenhuma repetição ilimitada: 2 tentativas sem progresso = bloqueio ou escalada fundamentada.

## V7
Siga [COMUNICACAO.md](COMUNICACAO.md). Trabalhadores não iniciam conversas entre si; somente Maestro pode autorizar handoff técnico específico. ACK único, resultados, blocos e decisões relevantes; mensagens curtas e evidências em disco. Só o Maestro consolida perguntas humanas.
