# Estratégia de uso das assinaturas

Você já pode experimentar a fábrica com um Claude Code, dois assentos autorizados de Codex e um Antigravity (quando CLIs e presets instalados). Os rótulos deste repo não são os nomes reais das contas. Configure e confira localmente.

| Assento lógico | Prioridade inicial | Alternativa |
|---|---|---|
| Líder Claude | Maestro, arquitetura difícil, síntese | Codex disponível |
| Codex executor | Implementar uma fatia, testes de unidade | Claude/Antigravity com capacidade comprovada |
| Codex revisão | Revisar código independente do autor, testar, depurar | Outro modelo quando possível |
| Antigravity | Pesquisa/design/UI/testes conforme ferramentas verificadas | Qualquer preset compatível |

Não é um benchmark de modelos. Não pressupomos capacidade ilimitada, nem que cada terminal adiciona uma cota. As cotas e regras de cada fornecedor prevalecem.

- Comece com time de três a quatro terminais, ative monitoramento de uso e observe RAM. Recrute sob demanda, não inicie 15 agentes permanentes.
- Use raciocínio maior em contrato/decisão crítica; modelo custo-eficiente para tarefas repetitivas testáveis. Compare duração, taxa de retrabalho, sucesso, contexto e consumo por WP, sem expor segredos.
- Se um limite for alcançado: pause, salve evidência, replaneje e retome de forma permitida com conta autorizada; não contorne limites/restrições.
- Contratar novos serviços não é pré-requisito. Só considere depois de medir gargalo real e custo versus entregas. Não compre ou configure gasto automático.

## Ferramenta implementada
O controle local `factoryctl.py` guarda medições oficiais inseridas pelo Maestro, identifica cota desconhecida/desatualizada/alta e bloqueia novos claims locais. Limite inicial de três WPs ativas para preservar o terminal líder; não é limite de API. Veja [CONTROLE-OPERACIONAL.md](CONTROLE-OPERACIONAL.md). Esta ferramenta não coleta consumo automaticamente, não impede terminal real de executar e não estima tokens ou saldo monetário. Consulte medidores oficiais e não omita janelas.

Cursor é uma quinta conta **opcional**. Configure preset real, smoke da comunicação e medidores oficiais; só então habilite o alias local em agent-routing.json. Não aumente automaticamente limite de trabalho, nem presuma que a assinatura seja ilimitada. Veja [CURSOR.md](CURSOR.md).

## V5
Consulte [PLANO-DE-EQUIPE.md](PLANO-DE-EQUIPE.md) e config/preset-catalog.json. Haiku/Sonnet/Opus são presets com a mesma cota Claude Max; codex1/codex2 informados pelo usuário devem ser verificados como contas distintas. Cursor agent funciona no shell segundo proprietário, smoke Maestri pendente. Use route_task.py e métricas por WP aceita; não baseie economia só em nome de modelo.
