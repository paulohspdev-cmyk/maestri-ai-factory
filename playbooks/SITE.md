# Trilha Site

## Equipe mínima sugerida
Maestro, Designer/Frontend, QA/Revisor; Backend somente quando necessário.

O Maestro coordena por WP, assegura revisão independente, e usa no máximo quatro agentes ativos por onda, ajustando mediante medição de cotas. Produto fixa os critérios antes de autorizar código.

## Etapas e gates
1. Defina objetivo, público, páginas, navegação, conteúdo autorizado, componentes e ações que devem funcionar.
2. Proponha design original, legível, responsivo, estados de interação, teclado e contraste. Obtenha aprovação visual quando necessário.
3. Implemente uma página funcional e os componentes reutilizáveis. Formulários exigem validação e destino definido; sem integração externa autorizada, demonstre em modo local explícito.
4. Teste build, links/rotas, ações, formulários, tamanho móvel e desktop, teclado, erros de console e recursos ausentes. Capture screenshots de viewport real.
5. Entregue fontes, inventário de assets/licenças, instruções locais, build reproduzível e evidência. Não publicar DNS/hosting automaticamente.

Aceite: navegação e ações requeridas funcionam; layout não corta conteúdo nos viewports-alvo.

V8: use af-tooling para escolher ferramentas mínimas por stack e instalar somente com autorização agrupada; use af-design-system, DESIGN-E-UX.md, tokens reais, design_audit.py e DESIGN-REPORT.md. Gate visual obrigatório; IHM selecione industrial-offline + ihm-ui e apenas simulador offline.
