# Trilha SaaS

## Equipe mínima sugerida
Maestro, Arquiteto, Backend, Frontend, QA/Revisor em ondas; Designer e Segurança sob demanda.

O Maestro coordena por WP, assegura revisão independente, e usa no máximo quatro agentes ativos por onda, ajustando mediante medição de cotas. Produto fixa os critérios antes de autorizar código.

## Entrega e etapas
1. Briefing: usuário-alvo, funcionalidades essenciais, jornadas, requisitos de autenticação, cobrança (somente simulação se necessária), dados e escopo de locatários.
2. Contrato: modelo de dados, API, permissões, estados da interface; decidir stack a partir do ambiente e manutenção. Usar dados sintéticos e configuração por variáveis.
3. Primeira fatia vertical: criar um registro real no banco local, consultá-lo na interface, atualizá-lo e lidar com erro. Evitar botão inerte ou falso sucesso.
4. Evoluir por módulo; isolar front/back, migrar banco descartável, integrar em base conhecida. Documentar portas e comandos; executar testes.
5. Gate: instalação limpa, build, testes unitários e de integração, navegação, persistência, validação, autenticação/autorizações e isolamento entre tenants se aplicável; testar falhas e responsividade. Segurança revisa segredos e escopo de permissões.
6. Entregar fontes, arquivo de exemplo de variáveis sem segredos, migrations, dados de demonstração, comandos de inicialização, screenshots e relatório. Nenhum deploy/cobrança sem autorização.

Aceite: critérios individuais demonstrados; uma jornada principal funciona ponta a ponta sem depender de mock não declarado.

V8: use af-tooling para escolher ferramentas mínimas por stack e instalar somente com autorização agrupada; use af-design-system, DESIGN-E-UX.md, tokens reais, design_audit.py e DESIGN-REPORT.md. Gate visual obrigatório; IHM selecione industrial-offline + ihm-ui e apenas simulador offline.
