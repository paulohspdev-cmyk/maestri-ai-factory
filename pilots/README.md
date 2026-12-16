# Pilotos de aceitação real

O piloto inicial [lista de tarefas](01-site/BRIEFING.md) usa um site local original. Não é produto pronto nem gera evidência falsa: os agentes devem criá-lo. O script opcional [qa-browser.cjs](01-site/qa-browser.cjs) fornece verificações de comportamento no Chromium via Playwright, já instalado ou com instalação aprovada separadamente; não instala nada. Execute contra a porta real do servidor local, por exemplo `node .factory/pilots/01-site/qa-browser.cjs http://127.0.0.1:8000`. O script bloqueia requisições fora da origem local; não abre sites públicos. Se Playwright/Chromium não estiver disponível, marque NÃO VERIFICADO e proponha teste manual documentado.

1. Crie um site novo com o scaffold, copie o briefing do piloto para BRIEFING.md, inicialize Git local e abra a partitura site.
2. Confirme cotas, recrute e delegue pelo Maestri. Registre mensagens e WPs.
3. Execute o teste automatizado e revisão independente em navegador real. O script não substitui todos os requisitos de acessibilidade.
4. Guarde screenshots e registros sanitizados e preencha DELIVERY. Não publique automaticamente.

O teste do browser exige site construído e dependência disponível; a validação local do kit testa sua sintaxe, não a implementação ainda inexistente.