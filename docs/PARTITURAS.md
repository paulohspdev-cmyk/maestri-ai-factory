# Partituras portáteis: pesquisa, importação e compatibilidade

## Referências e decisão
- [Guia oficial](https://www.themaestri.app/pt-br/docs/partituras) — layout, papéis embutidos, conflitos, comandos e importação.
- [Maestri Wire](https://www.themaestri.app/en/docs/wire) — v1 permanece legível; v2 pode incluir histórico e anexos. Escolhemos v1 sem histórico.
- [Guia do Maestri](https://github.com/arthurspk/guiadomaestri) — catálogo de tecnologia e exemplos concretos de estrutura v1 (appVersion 0.45.6). Estudamos o modelo API REST/OpenAPI e os campos e regras de referências do builder/validador; gerador e conteúdo da Factory são nossos.
- [SDD Maestri](https://github.com/AndreRenatoMenezes/SDD-Maestri) — contrato, work packages, responsabilidade por caminho e revisão independente.
- [Maestri Squad](https://github.com/flaviorg/maestri-squad) — organização de equipe por tarefa.
- [Maestri Pstack](https://github.com/lucaspolizeli/maestri-pstack) — membros reais, andares e ciclos de revisão.

Não importamos nem executamos partituras externas. Algumas incluem flags de permissões amplas, modelos específicos, ou muitos terminais ao mesmo tempo. Evitamos reproduzir isso. Os JSON usam a estrutura observada e campos portáteis; o rótulo `agentType: codex` é uma hipótese de interoperabilidade a verificar no app (alterar pelo preset local em caso de divergência). Não incluímos portais de dispositivo de schema não confirmado, hooks automáticos ou anexos. `appVersion` indica versão de referência, não versão real instalada.

## Primeiro uso
1. Clone o kit e rode `python scripts/validate_factory.py`, `python scripts/validate_partituras.py`.
2. Abra workspace de teste em diretório separado. Na biblioteca Partituras, menu ⋯ → Importar Partituras, selecione **00-smoke.maestripartitura**.
3. Revise a prévia, as responsabilidades e comandos; escolha escopo. Se o importador rejeitar qualquer campo, anote versão/erro; não force. Selecione os papéis/presets localmente quando necessário.
4. Adicione ao canvas somente após revisar os comandos. O líder executa `claude`; colega `claude`. Confirme conta e modo Maestro, edite os terminais se preciso. Sem comandos de bypass.
5. No terminal líder, cole a instrução COMEÇAR. Rode `maestri list`, confira os nomes, envie uma pergunta de smoke via `maestri ask`, observe a resposta e `maestri check`.
6. Se aprovado, importe **01-fabrica-dinamica**; confirme as 19 responsabilidades na lista (se o host importar só roles em uso, descubra os sidecars `.maestri/roles`). Para cada projeto, aplique **apenas uma** partitura de trilha.
7. Importe **08-bootstrap** para configuração orientada e siga [BOOTSTRAP.md](../BOOTSTRAP.md). Fixe presets/contas reais para Claude Maestro/Sonnet/Haiku, Cursor, Antigravity e Codex A/B de reserva; valide diálogo e revisão independente. Selecione uma partitura, edite se necessário e exporte uma cópia revisada para comparação. Nunca envie conta, credencial ou histórico ao repo público.

## Critérios de aceitação no Windows
- A prévia e os nós são exibidos, cada nó possui papel correto, Maestro marcado e todos os cabos/notas legíveis.
- Terminal Claude executa, terminal Claude trabalhador executa com tipo/preset certo e responde ao Maestro; conta selecionada é a esperada.
- Fábrica dinâmica importa/descobre roles, recruta um agente usando preset real, e persiste resultados em disco.
- Adicionar uma trilha não abre editor industrial, dispositivo, conexão externa ou arquivo de cliente automaticamente.
- Um piloto site usa construtor e revisor distintos para criar, construir, executar, testar e documentar uma jornada.

Estado: estrutura e geração validadas localmente; importação, campos runtime, contas e operações da GUI aguardam o app real. Reporte o erro concreto; nunca declare execução concluída sem evidência.
A partitura 07-qualidade é um modelo de auditoria; use em ambiente de projeto autorizado, com equipe anterior pausada ou trabalho coordenado. Recrute Cursor como núcleo, não embutido automaticamente: confirme preset na documentação [CURSOR.md](CURSOR.md).

V7: cada partitura contém nota COMUNICAÇÃO MÍNIMA com ligações aos terminais, e papéis incluem protocolo. Smoke: uma ordem, um ACK, um resultado curto; sem conversa lateral.
