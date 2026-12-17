# Primeira regência em 15 minutos (estimativa; depende do ambiente)

## 1. Instalar/verificar, sem mudar sua máquina automaticamente

No PowerShell do Windows, verifique `git --version`, `claude --version`, `codex --version`, `agy --version` (se disponível) e `maestri --help` dentro de um terminal do Maestri. Não presuma que a assinatura instala a CLI. Use instaladores oficiais se algo faltar. Leia [configuração](docs/CONFIGURACAO-MAESTRI.md).

`powershell -NoProfile -File .\scripts\Test-FactoryEnvironment.ps1` faz descoberta sem instalar ou logar nada. Se o PowerShell bloquear a execução, não desabilite a política global: revise o script e use uma sessão autorizada.

## 2. Projeto separado

Para iniciar um projeto novo offline, execute da raiz deste repo (Python 3.10+):

```powershell
python scripts/new_project.py "C:\projetos\meu-produto" --kind saas
```

O destino deve ser novo/vazio; cria SPEC, TASKS, EVIDENCE, briefing, playbook, instruções e roles, sem instalar stack nem inicializar Git. Edite o briefing. Se desejar Git local, rode `git init` no projeto, revise e crie o primeiro commit. Para projeto existente, não sobrescreva AGENTS.md: faça uma mesclagem revisada. Use um repositório privado para projetos de clientes.

## 3. Importar uma Partitura (recomendado)

Importe individualmente `partituras/00-smoke.maestripartitura` na biblioteca, revise comandos, depois adicione ao canvas de teste. Confira [docs/PARTITURAS.md](docs/PARTITURAS.md). Em projeto gerado, use `.factory/partituras/` e escolha a trilha correta. Se o formato não importar, siga a configuração manual abaixo.

## 3b. Um terminal Maestro manual

No Maestri, crie Workspace → diretório do projeto. Crie um terminal, selecione o seu preset líder, marque **Maestro** em Editar Terminal → Detalhes. Em Editar Terminal → Agente → Descobrir Responsabilidades, importe os arquivos role.json do projeto (nomes AF-*). Alternativa: Configurações → Agentes → Responsabilidades, cole os prompts dos JSON. Atribua AF-Maestro ao líder. Em ambiente Windows gráfico, selecione Local.

## 4. Prompt de partida

Cole no compositor do terminal líder (mencione @Maestro quando disponível):

> Leia AGENTS.md, FACTORY-MAESTRO.md e .factory/BRIEFING.md na raiz deste projeto, LEIA o playbook .factory/PLAYBOOK.md. Faça o preflight e descubra os presets e contas reais. Monte somente a equipe mínima para o escopo; crie/conecte notas de SPEC, TASKS e EVIDENCE; recrute um colega de teste, peça uma resposta de confirmação via Maestri e mostre evidências. Não comece implementação até eu aprovar escopo, time e orçamento.

No workspace do próprio kit, o líder lê MAESTRO.md em vez de FACTORY-MAESTRO.md e não cria código de um produto no repo público.

## 5. Primeiro teste de integração real

1. Em líder: `maestri list`, `maestri preset list`, `maestri role list`. Confira modo Maestro e presets disponíveis.
2. Se as conexões ainda não existirem, recrute um colega usando os nomes reais (exemplo: `maestri recruit "Smoke" --preset "<nome real>" --role "AF-Revisor"`, ajuste via `maestri recruit --help`) ou crie manualmente.
3. Use `maestri ask "Smoke" "Responda pelo Maestri que recebeu este teste, sem editar arquivos."`. O colega usa `maestri list` e responde ao líder.
4. Confira `maestri check "Smoke"` e a resposta; registre o resultado. Sem comunicação NÃO inicie equipe autônoma.
5. Para uso de Windows MCP, cumpra o smoke test separado em [docs/WINDOWS-MCP.md](docs/WINDOWS-MCP.md).
6. Quando o time estiver funcional, selecione os nós/ligação/notas e salve uma Partitura pelo menu de contexto. Verifique comandos antes de reutilizá-la.

Não confunda biblioteca de roles com um arquivo de Partitura. O layout é criado no seu ambiente para incorporar os presets reais, não comandos inventados.

## 6. Controle de execução e skills (V3)
Na raiz de projeto gerado, rode `python .factory/scripts/factoryctl.py init`. Leia `.factory/docs/CONTROLE-OPERACIONAL.md`; registre uso real por janela antes do claim. Confirme as skills em `.agents/skills/` e `.claude/skills/`. Para primeiro projeto real, use `.factory/pilots/01-site/BRIEFING.md` e critérios do teste de navegador. Rotinas desligadas por padrão até aprovação. A suíte do kit é `python scripts/check_all.py`.

## 7. Qualidade e Cursor (V4)
Leia `.factory/docs/QUALIDADE-DE-CODIGO.md`: selecione perfis de stack e inicie o quality gate. Para auditoria de projeto existente, use partitura `07-qualidade.maestripartitura`. Consulte `.factory/docs/CURSOR.md` para teste de shell e preset do segundo programador/QA, obrigatório no smoke do núcleo.

## 8. V5 — configuração a partir de um terminal
Leia [BOOTSTRAP.md](BOOTSTRAP.md) e [PLANO-DE-EQUIPE.md](docs/PLANO-DE-EQUIPE.md). O proprietário confirmou `claude`, `agy`, `agent`, `codex`. Abra Claude em modo Maestro, cole o prompt de bootstrap. Teste presets e contas reais, preencha readiness local, siga política de decisão única e método Windows mais eficiente. O kit não concede acesso geral nem instala automaticamente sem aprovação.

## 9. V6 — equipe principal
Claude Sonnet Maestro + Sonnet builder + Haiku operador, Cursor segundo builder/QA, Antigravity design. Codex A/B (B condicional) reserva justificada. Até 5 terminais ativos; configure 12 perfis, não abra todos. Leia PLANO-DE-EQUIPE.

## V7 — prompt único
Cole [PRIMEIRO-PROMPT.md](PRIMEIRO-PROMPT.md) no único Claude Sonnet em modo Maestro, em workspace autorizado. O protocolo de comunicação mínima: [COMUNICACAO.md](docs/COMUNICACAO.md).
