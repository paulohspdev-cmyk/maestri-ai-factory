# Integração com Projetos da Fábrica (opcional)

Habilitar por projeto, criando `.factory/segundo-cerebro.json` no projeto:
```json
{ "habilitado": false, "vault": "<VAULT>", "modo": "leitura",
  "mcp": "sc-mcp", "max_notas_por_consulta": 3, "max_caracteres_por_nota": 6000,
  "permitir_modelos_gratuitos": false }
```
Com `habilitado:false` (padrão) ou ausente, os agentes não consultam o vault. Nunca carregar o vault inteiro; uso via MCP `sc_*` ou `sc.py` (leitura). Skill: `af-segundo-cerebro`. Papéis: `AF-CuradorConhecimento`, `AF-AuditorConhecimento`. Partitura: `AF · Segundo Cérebro (consulta e curadoria)`.
