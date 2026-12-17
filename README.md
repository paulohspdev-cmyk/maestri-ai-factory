# Maestri AI Factory

Fábrica de projetos originais orquestrada no Maestri: SaaS, aplicações Android, sites, interfaces IHM e software PLC/CLP em ambiente offline. Não é uma implementação do próprio Maestri: é um kit para equipes de agentes que entregam arquivos, código, testes e evidências.

## Começar no Windows — V5

**[BOOTSTRAP.md](BOOTSTRAP.md)**: cole um único prompt no terminal Claude em Modo Maestro. [Plano de equipe/modelos](docs/PLANO-DE-EQUIPE.md), [autonomia e decisões](docs/AUTONOMIA-E-DECISOES.md), [automação Windows rápida](docs/AUTOMACAO-WINDOWS.md). Comandos informados: `claude`, `agy`, `agent`, `codex`. Presets e integração precisam de smoke local.


1. Faça login nas CLIs que você já utiliza e confirme os presets no Maestri (Claude Code, Cursor, Antigravity e Codex de reserva, quando instalados e disponíveis).
2. Clone este repositório: `git clone https://github.com/paulohspdev-cmyk/maestri-ai-factory.git`.
3. Leia [START-HERE.md](START-HERE.md) e [docs/CONFIGURACAO-MAESTRI.md](docs/CONFIGURACAO-MAESTRI.md).
4. Crie um workspace apontando para o projeto real (repositório separado), com um terminal líder em Modo Maestro.
5. Descubra/importe as responsabilidades da pasta `.maestri/roles/` (ou cole o prompt de cada role nas Configurações → Agentes).
6. Entregue [MAESTRO.md](MAESTRO.md) ao líder, seguido do [briefing](templates/BRIEFING.md) preenchido. Escolha um [playbook](playbooks/README.md).
7. Comece pelo teste de comunicação e só depois autorize a implementação. O líder deverá recrutar o time necessário, delegar, validar e registrar evidências.

## Partituras reutilizáveis

Nove modelos próprios em formato nativo v1, com papéis e canvas definidos: [catálogo de partituras](partituras/README.md). Comece pelo smoke, depois a fábrica dinâmica ou uma trilha. Verifique comandos, contas e compatibilidade antes de adicionar ao canvas. [Guia de importação](docs/PARTITURAS.md).

## Qualidade V4

- [Auditoria e gate](docs/QUALIDADE-DE-CODIGO.md) com 6 perfis combináveis, ferramentas de lint, código morto, clones, tipos, testes, segurança e revisão lógica; auditor local sem dependências.
- [Cursor CLI — segundo programador e QA](docs/CURSOR.md) por preset de terminal, núcleo após smoke e quota; até cinco terminais incluindo líder.
- Partitura [Auditoria de código](partituras/07-qualidade.maestripartitura), AuditorCodigo e TestEngineer.

## Operação V3

- [21 skills](docs/SKILLS.md) compatíveis com projetos Claude Code, Codex e Antigravity (verificar descoberta na versão instalada).
- [Controle operacional local](docs/CONTROLE-OPERACIONAL.md): SQLite, cotas observadas, claims, conflitos de caminhos, revisão e retomada.
- [Rotinas](routines/README.md): quatro prompts para configurar manualmente, desligados por padrão.
- [Piloto de aceitação](pilots/README.md): missão site, teste de navegador opcional e prova do trabalho de agentes distintos.
- Suíte offline: `python scripts/check_all.py`.

## Arquitetura

- **Maestro** coordena e não substitui os executores.
- **Produto + Arquiteto** definem o contrato, a arquitetura e os critérios de aceite.
- **Especialistas** implementam em módulos ou andares isolados (Git).
- **QA + Revisor** validam de forma independente; problemas retornam aos responsáveis.
- **Release** prepara entrega; publicação, push e merge dependem de autorização explícita.
- **Operador Windows** é o único a operar a interface gráfica por vez, quando necessário.

## Que tipo de projeto?

| Trilha | Playbook | Entrega verificável |
|---|---|---|
| SaaS | [saas](playbooks/SAAS.md) | Aplicação utilizável, banco, API, testes, ambiente local |
| Site | [site](playbooks/SITE.md) | Site responsivo, build, screenshots e teste de interações |
| Android | [android](playbooks/ANDROID.md) | Build debug, execução em emulador, testes |
| IHM | [ihm](playbooks/IHM.md) | Protótipo ou projeto offline, telas e mapa de tags simulado |
| PLC/CLP | [plc](playbooks/PLC.md) | Código/projeto offline, critérios e testes em simulador |

## Segurança

Dados reais, credenciais, arquivos de clientes e projetos industriais não entram neste repositório público. A política para IHM/PLC é **offline/simulação por padrão**, sem transferência para controlador, alteração online, acionamento, bypass de intertravamentos ou comando de equipamento real. Consulte [docs/SEGURANCA-OT.md](docs/SEGURANCA-OT.md).

## Estado do kit

Versão 9: Claude-first, Cursor núcleo, Codex reserva, nove partituras, 21 skills, 19 papéis, catálogo e roteamento por capacidade comprovada, controle de WPs, memória local, rotinas e documentação operacional, papéis portáteis, templates, ferramentas de verificação local e fluxos especializados. Importação e operação devem ser validadas no Maestri/Windows do usuário. Não contém credenciais nem pressupõe cotas ilimitadas.


Validação local completa: `python scripts/check_all.py`. Para comprovar que o Maestri está orquestrando terminais reais, siga [docs/TESTE-DE-ACEITACAO.md](docs/TESTE-DE-ACEITACAO.md).

## V7 — iniciar com um terminal
Crie um Claude Sonnet em modo Maestro e cole [PRIMEIRO-PROMPT.md](PRIMEIRO-PROMPT.md). O protocolo [COMUNICACAO.md](docs/COMUNICACAO.md) está embutido nos 19 papéis e nove partituras; configuração e smoke reais são necessários, não uma promessa de instalação automática.

## V8 — ferramentas e design
[Catálogo/instalação](docs/FERRAMENTAS-E-INSTALACAO.md) com 30 opções, inventário tooling_plan.py, execução pelo instalador autorizado e smoke de MCP. [Design e UX](docs/DESIGN-E-UX.md) com auditor de contraste, fontes/licenças, screenshots, acessibilidade e qualidade visual. 21 skills.

V9: Codex nativo sem wrappers; segunda conta opcional, comprovada pelo Maestri. Preserve instalação/relatório/readiness local e retome pendências; não reconfigure tudo.

**V10:** autonomia global segura dos 4 agentes e presets dinamicos: [docs/AUTONOMIA-GLOBAL.md](docs/AUTONOMIA-GLOBAL.md).


V10.5: estado final, conta 2 do Codex e guia de inicio em `docs/ESTADO-FINAL.md`.
