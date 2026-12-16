# Maestri AI Factory

Fábrica de projetos originais orquestrada no Maestri: SaaS, aplicações Android, sites, interfaces IHM e software PLC/CLP em ambiente offline. Não é uma implementação do próprio Maestri: é um kit para equipes de agentes que entregam arquivos, código, testes e evidências.

## Começar no Windows

1. Faça login nas CLIs que você já utiliza e confirme os presets no Maestri (Claude Code, Codex e Antigravity, quando instalado e disponível).
2. Clone este repositório: `git clone https://github.com/paulohspdev-cmyk/maestri-ai-factory.git`.
3. Leia [START-HERE.md](START-HERE.md) e [docs/CONFIGURACAO-MAESTRI.md](docs/CONFIGURACAO-MAESTRI.md).
4. Crie um workspace apontando para o projeto real (repositório separado), com um terminal líder em Modo Maestro.
5. Descubra/importe as responsabilidades da pasta `.maestri/roles/` (ou cole o prompt de cada role nas Configurações → Agentes).
6. Entregue [MAESTRO.md](MAESTRO.md) ao líder, seguido do [briefing](templates/BRIEFING.md) preenchido. Escolha um [playbook](playbooks/README.md).
7. Comece pelo teste de comunicação e só depois autorize a implementação. O líder deverá recrutar o time necessário, delegar, validar e registrar evidências.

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

Versão inicial: documentação operacional, papéis portáteis, templates, ferramentas de verificação local e fluxos especializados. Importação e operação devem ser validadas no Maestri/Windows do usuário. Não contém credenciais nem pressupõe cotas ilimitadas.


Validação local: `python scripts/validate_factory.py`. Para comprovar que o Maestri está orquestrando terminais reais, siga [docs/TESTE-DE-ACEITACAO.md](docs/TESTE-DE-ACEITACAO.md).
