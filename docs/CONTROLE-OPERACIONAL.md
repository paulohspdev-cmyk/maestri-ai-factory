# Controle de execução, memória e cotas

A Factory inclui `factoryctl.py`, ferramenta local (Python 3.10+ e SQLite da stdlib). Ela não chama o Maestri, não lê tokens, não consulta provedores, não controla processos nem impõe aprovação no aplicativo. O Maestro deve seguir seus resultados. Só funciona na pasta de um projeto gerado, nunca na raiz do kit público.

## Inicializar e observar
Na raiz do projeto (não do kit):
```powershell
python .factory/scripts/factoryctl.py init
python .factory/scripts/factoryctl.py quota-report
python .factory/scripts/factoryctl.py status
```
Use os medidores de uso do Maestri/fornecedor para cada conta autorizada. Registre percentual **usado** e janela; se o medidor mostra restante, converta. Exemplo ilustrativo (não representa sua conta):
```powershell
python .factory/scripts/factoryctl.py quota-set --account codex-a --window session --used 30
python .factory/scripts/factoryctl.py quota-set --account codex-a --window weekly --used 65
python .factory/scripts/factoryctl.py quota-set --account codex-b --window session --used 20
```
Opcional: `--observed-at 2026-12-16T15:00:00-03:00` e `--reset-at` com data/fuso da janela real. Registre **todas as janelas aplicáveis** que o fornecedor informa. O programa só conhece os medidores inseridos, não detecta uma janela omitida. UNKNOWN sem registro, STALE após duas horas ou reset informado já passado, WARN a partir de 75%, HOLD a partir de 90%. Limiares são escolha conservadora configurável, não limites do provedor. Não estime cotas ou preços por número de mensagens.

## Fluxo de uma WP
Depois do contrato aprovado, copie os IDs e caminhos de TASKS.md:
```powershell
python .factory/scripts/factoryctl.py task-add WP-001 --objective "Implementar lista" --path src/lista
python .factory/scripts/factoryctl.py claim WP-001 --agent Builder --account claude-principal
python .factory/scripts/factoryctl.py submit WP-001 --agent Builder --evidence .factory/EVIDENCE.md
python .factory/scripts/factoryctl.py review WP-001 --reviewer QA --account cursor --result pass --evidence .factory/QA-WP-001.md
```
A revisão registra que o revisor realmente executou o trabalho; o comando não reserva uma sessão de QA nem consulta sua cota. Confirme cota e capacidade do QA antes de solicitar a revisão. O último exemplo pressupõe evidência independente de QA realmente existente; não crie arquivo vazio para passar. IDs e contas são declarações locais, não identidade autenticada. Para WP só de leitura, use `--read-only`; para dependências já cadastradas, `--depends WP-001` (repetível). Claims checam estado, dependências DONE, quota, quatro WPs ativas no máximo (vaga para o líder), um WP por agente, duas WPs Claude compartilhadas quando OK e uma em WARN, uma por demais contas e conflito de caminhos entre WPs. Os caminhos são metadados, **não uma sandbox**; agentes precisam respeitá-los.

O fluxo é TODO → RUNNING → REVIEW → DONE/FAIL. Uma falha permite duas novas tentativas; depois escale. Para bloquear:
```
python .factory/scripts/factoryctl.py block WP-001 --by Maestro --reason "SDK ausente"
```
Reivindicar bloqueada exige `--resume-approved` só depois de aprovação humana. Nenhum teste é executado automaticamente por review; o revisor atesta o resultado com evidência real. O programa verifica que o arquivo existe, que o revisor/conta diferem do executor e que a evidência de QA é distinta, não que os testes passaram de fato.

## Memória
```
python .factory/scripts/factoryctl.py note --by Maestro --kind decision --wp WP-001 --text "Contrato aprovado; usar dados sintéticos"
python .factory/scripts/factoryctl.py resume
```
O estado e eventos ficam em `.factory/local/state.sqlite3` (ignorados pelo Git). Transações serializam claims. O relatório resume quotas, WPs e os últimos 15 eventos e sinaliza WP RUNNING há mais de 45 minutos desde a última atualização (não prova que o agente travou). Leia também MEMORY.md e RESUME.md; atualize checkpoints e evidências versionáveis no repositório privado do projeto. Não grave segredos, tokens, dados sensíveis nem logs completos. Não envie a base SQLite a terceiros.

SPEC, TASKS e DECISIONS são o contrato versionado; a base registra transições operacionais. O Maestro reconcilia ambos. Se houver divergência, pare e confira o estado real em Git/Maestri. O controle é aplicável a qualquer CLI, mas a conformidade do agente depende do uso correto.
## Gate de qualidade V4
O controle de WPs continua independente: antes de solicitar review/pass, o Maestro e o QA devem consultar o quality_gate correspondente à stack e atestar checks reais. Leia [QUALIDADE-DE-CODIGO.md](QUALIDADE-DE-CODIGO.md). Cursor integra o núcleo no catálogo lógico; readiness e quotas continuam obrigatórias, sem consumo automático. Codex reserva é governado pelo roteador e Maestro, não bloqueio de processo do factoryctl.
