# Configuração do Maestri no Windows

Referência em 16/12/2026; nomes de botões podem variar por versão. Confira [documentação oficial](https://www.themaestri.app/pt-br/docs/intro), [Windows](https://www.themaestri.app/pt-br/windows) e [changelog Windows](https://www.themaestri.app/pt-br/windows/changelog) antes de mudar configurações.

## Pré-requisitos
- Windows conforme versão suportada pelo app, Git, PowerShell, Python opcional para scripts deste kit.
- Maestri atualizado, Agentes CLI instalados e autenticados pelo fluxo de cada fornecedor. O Maestri não fornece modelos nem tokens de IA.
- Em Configurações → Agentes → Contas, configure as contas Codex e Claude que possui (separadas por nomes que você reconheça). Nunca envie token ou senha em notas. A seleção de conta no terminal/preset vale no próximo início.
- Presets em Configurações de terminal/Agentes. Dê nomes reconhecíveis para o líder, executor, revisor e Antigravity. Confira comandos locais (não assumimos ID de modelo). Na documentação recente, Codex no Windows utiliza `--no-daemon` no preset para evitar confusão entre terminais; siga o troubleshooting da sua versão, não configure acesso irrestrito.
- Configurações → Agentes → Uso: quando disponível, ative medidores de cotas. Inicie com até 5 terminais e observe RAM, consumo e progresso. Não confunda limites de assinatura com limites independentes por terminal.

## Workspace, responsabilidades e conexões
1. Um workspace por projeto, diretório raiz do repositório de código. Em projeto novo, primeiro prepare Git e o commit base.
2. Terminal líder, aba Detalhes → Maestro.
3. Arquivo AGENTS.md/CLAUDE.md no projeto; opção de sincronização se utilizar ferramentas diferentes, sem sobrescrever instruções de cliente.
4. Cada JSON em .maestri/roles é uma responsabilidade portátil; em Editar Terminal procure Descobrir Responsabilidades. O Maestri pode reiniciar terminal ao mudar o papel, portanto só faça quando seguros.
5. Uma estrela de conexões (Maestro aos colegas), notas SPEC/TASKS/EVIDENCE. Opcional: Banda para equipe compatível no mesmo andar. Não confunda cabo direto com acesso a qualquer terminal. Verifique pelos nomes em maestri list.
6. Para trabalho concorrente em código, use Andares Git com branches/worktrees (isolamento ligado), não só telas diferentes. Aterrissar/pousar integra trabalho commitado, faça revisão antes. Projetos proprietários binários podem exigir operação sequencial em cópias de projeto e não merge textual.
7. Portais web e dispositivos quando suportados pelo ambiente. Windows MCP é uma integração separada instalada no host Windows, não um substituto para Git ou testes automatizados.

## CLI de orquestração
```text
maestri list
maestri preset list
maestri role list
maestri recruit --help
maestri ask --help
maestri check --help
maestri floor --help
maestri note --help
maestri notify --help
```
Exemplo com placeholders: `maestri recruit "Builder" --preset "<preset real>" --role "AF-Frontend"`. Se a ajuda da versão divergir, adapte ou use a interface; nunca invente comandos. A comunicação deve ser confirmada via ask-back.

Para problemas do Codex, consulte [Solução de problemas](https://www.themaestri.app/pt-br/docs/troubleshooting) (PATH/variáveis MAESTRI_*, versão, daemon, sandbox). Mantenha os controles de segurança e aprove apenas o necessário; não modifique automaticamente regras globais.

## Partituras
Selecione os terminais, notas e conexões; botão direito → Partituras → Criar nova. Exporte para reutilizar. Leia os comandos e não inclua chaves, caminhos pessoais, logs ou históricos. Uma partitura pode iniciar comandos ao ser aplicada. A Factory inclui nove modelos gerados no formato v1 com validação estrutural, ainda não importados em Maestri real. Veja [PARTITURAS.md](PARTITURAS.md) e faça o teste de comunicação. Confira também [Computer Use](COMPUTER-USE.md).

## V5
Use BOOTSTRAP.md para configuração assistida, config/preset-catalog.json para presets e [PLANO-DE-EQUIPE.md](PLANO-DE-EQUIPE.md). Crie/reutilize presets validados sem sobrescrever, e mantenha aprovações granulares. Único Maestro consolida decisões humanas; workers enviam ao Maestro. Certas CLIs/sistema ainda exibem prompts de permissão obrigatórios.

V9: use somente codex nativo, selecione conta pelo menu Conta do terminal ou preset. Caso disponível, Configurações → Agentes → Contas permite autenticar uma segunda conta, cujo login o dono confirma. Ver [Terminais](https://www.themaestri.app/pt-br/docs/terminals). Sem segunda conta verificada, mantenha codex-b desabilitada; não criar aliases executáveis.
