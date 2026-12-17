# Regras do Vault

1. **R01** id único, formato válido, prefixo coerente com o tipo.
2. **R02** nome de arquivo único em todo o vault (sem diferenciar maiúsculas/acentos): `[[Nome]]` nunca ambíguo.
3. **R03** nome do arquivo = título; sem `\ / : * ? " < > | # ^ [ ]`.
4. **R04** campos obrigatórios presentes, enums e datas válidos.
5. **R05** `validacao` acima de `rascunho` exige fontes, revisor e data de revisão.
6. **R06** `testado_laboratorio`/`validado_campo` exige link para nota de evidência.
7. **R07** categoria/subcategoria existem na taxonomia e batem com a pasta.
8. **R08** todo `[[link]]` resolve para exatamente um arquivo.
9. **R09** nota sem link de entrada nem relacionados = órfã (aviso).
10. **R10** nunca armazenar senhas, tokens, chaves privadas ou dados de clientes; usar placeholders e cofre de credenciais.
11. **R11** `confidencial`/`restrito` nunca saem pelo MCP nem vão a modelos gratuitos/externos.
12. **R12** exemplos e valores sintéticos precisam estar marcados; nenhum exemplo é apresentado como fato.

## Operações
- Nova nota: `sc.py nova-nota TIPO "Título" --cat NN --sub SS --apply` (gera id e usa o template).
- Antes de criar: buscar duplicatas (`sc.py duplicados`, `sc_buscar` no MCP).
- Correções automáticas: `sc.py reparar` simula por padrão; nada é apagado sem aprovação humana.
- Agentes e MCP só **propõem** em `_REVISAO/`; a promoção para a base é ato humano (ou do curador autorizado) após auditoria.
- Mudanças de esquema: registrar em `_GOVERNANCA/Decisões.md` e subir `versao` do `esquema.json`.
