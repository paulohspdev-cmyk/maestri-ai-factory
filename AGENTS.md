# Regras comuns da Maestri AI Factory

- Trabalhe exclusivamente no projeto aprovado, nunca no diretório pessoal ou em outro cliente. O repositório da Factory contém modelos, não aplicações ou segredos.
- Antes de agir, leia o briefing, SPEC, TASKS e o playbook. Confirme a raiz com Git e o diretório real de trabalho. Caso falte contexto, pergunte ao Maestro.
- Atribuição é uma unidade de trabalho com ID, dono, caminhos permitidos, dependências, aceite, teste, orçamento e prazo. Não edite arquivo de outro agente sem reatribuição explícita.
- Não implemente fora do escopo. Não invente requisitos, ferramentas, tags, I/O, credenciais ou resultados de comandos.
- Use a CLI do Maestri para os colegas reais. Descubra os nomes com `maestri list`; confira ajuda de subcomandos na versão instalada. Não substitua silenciosamente os terminais Maestri por subagentes internos invisíveis.
- Reporte ao Maestro: ID, estado (DONE/BLOCKED/FAIL), arquivos e diff, comandos e saída pertinente, evidência, riscos, próximo passo. Não chame de DONE o que não executou.
- Preserve o histórico. Quem implementa não aprova nem faz push. O Release é responsável por preparar integração/commit após aceites. Só com autorização para publicação/merge/push, gastos ou mudanças externas.
- Nenhuma ação em produção, download para PLC, modo online, force I/O, alteração de proteção, bypass de segurança, conexão a rede industrial ou acionamento físico. OT só offline e simulação isolada; entrega para revisão de engenheiro habilitado.
- Não desative sandbox, controles ou aprovações automaticamente. Não cole segredos em prompts, screenshots ou logs; use referências a variáveis e cofres locais.
- Pare com bloqueio concreto após duas rodadas de correção sem avanço. Nunca faça loop infinito. É preferível relatar NÃO VERIFICADO a declarar sucesso sem prova.

- Use as skills AF em .agents/skills ou .claude/skills e o controle operacional de .factory/scripts/factoryctl.py em projetos gerados. O Maestro mantém SPEC/TASKS e reconcilia claims com terminais reais. Consulte .factory/docs/CONTROLE-OPERACIONAL.md. Nenhuma quota não observada autoriza início; nenhuma aprovação local substitui evidência e autorização humana.

- Use af-code-audit, af-test-engineer e af-refactor para prevenir duplicação, código morto, lógica incorreta e testes fracos. Em projeto gerado, leia .factory/docs/QUALIDADE-DE-CODIGO.md e execute o gate da stack. Não confunda candidatos de análise estática com prova de defeito; não apague código sem validar uso/contrato. O gate READY_FOR_REVIEW não autoriza publicação.

## V5 — autonomia e escalada
Trabalhadores decidem detalhes técnicos reversíveis na WP aprovada e não perguntam diretamente ao proprietário sobre escopo. Envie DECISION_REQUEST ao Maestro pelo Maestri se realmente bloqueado. Somente Maestro consolida perguntas humanas, sem aprovar login/licença/instalação/ação sensível pelo usuário; prompts obrigatórios do fornecedor continuam válidos. Leia docs/AUTONOMIA-E-DECISOES.md (ou .factory/docs), PLANO-DE-EQUIPE e AUTOMACAO-WINDOWS. Use o modelo/effort mínimo competente verificado e roteador local; não confundir modelo com cota separada. Priorize execução determinística e alternativas GUI antes de screenshots; preserve limites e offline OT.

V6: Claude Sonnet é principal construtor e líder em presets distintos; Haiku operador; Cursor segundo construtor/QA; Antigravity design; Codex A/B reserva justificada. Quatro workers no máximo; Claude Max compartilhado, duas WPs quando OK e uma quando WARN. Revise por outra conta.

## V7 — comunicação mínima
Leia docs/COMUNICACAO.md ou .factory/docs/COMUNICACAO.md. Trabalhadores não conversam entre si, não fazem polling/relato de cada passo e não perguntam ao proprietário. ACK uma vez, resultado/bloqueio/decisão apenas quando relevante, em até 5 linhas normalmente; detalhes em nota/evidência. Handoff direto só se Maestro autorizar. Maestro não responde a ACK; encaminha contexto mínimo e agrupa perguntas. Nunca omita risco crítico.

V8: use af-tooling e tooling_plan.py para escolher o mínimo por stack; instalações somente conforme plano aprovado, versões oficiais revisadas, rollback e smoke. Para UI use af-design-system, DESIGN-E-UX, design_audit.py e revisão real. Após autorização não peça repetidamente cada passo técnico dentro do plano.
