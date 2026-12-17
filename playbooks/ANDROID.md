# Trilha Android

## Equipe mínima sugerida
Maestro, Android, Designer, QA/Revisor; Backend conforme contrato.

O Maestro coordena por WP, assegura revisão independente, e usa no máximo quatro agentes ativos por onda, ajustando mediante medição de cotas. Produto fixa os critérios antes de autorizar código.

## Etapas e gates
1. Defina versão mínima, dispositivos-alvo, necessidade offline, permissões, armazenamento e integrações. Descubra JDK, SDK, Gradle e emulador instalados; não presuma disponibilidade.
2. Escolha stack compatível (por exemplo Kotlin/Compose ou alternativa aprovada); defina telas, navegação e comportamento em rotação, retorno e ausência de rede.
3. Implemente jornada principal e testes; minimize permissões e evite credenciais no APK.
4. Rode comando Gradle documentado, testes e build debug. Se autorizado, execute em emulador isolado; capture telas e logs sanitizados. Teste inicialização, navegação, erro, persistência e retorno.
5. Entregue fontes, APK debug se gerado, versão do ambiente e instruções de build; sem Play Store, chave de assinatura de release ou dispositivo real sem aprovação.

Aceite: APK debug compila; execução e cenários reais no emulador são registrados. Se não houver emulador, rotule execução NÃO VERIFICADA.

V8: use af-tooling para escolher ferramentas mínimas por stack e instalar somente com autorização agrupada; use af-design-system, DESIGN-E-UX.md, tokens reais, design_audit.py e DESIGN-REPORT.md. Gate visual obrigatório; IHM selecione industrial-offline + ihm-ui e apenas simulador offline.
