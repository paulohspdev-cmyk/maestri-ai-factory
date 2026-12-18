# Esquema de Metadados

Fonte de verdade legível por máquina: `_GOVERNANCA/esquema.json` (versão 1). Validação: `python -I _FERRAMENTAS/sc/sc.py metadados`.

## Campos (todos os fichas — ordem fixa)
| Campo | Obrig. | Regra |
|---|---|---|
| id | sim | `SC-AAA-XXXXXXXX` aleatório, permanente, nunca derivado do título, nunca reutilizado |
| titulo | sim | igual ao nome do arquivo |
| aliases | sim | lista (pode ser vazia) |
| tipo | sim | um dos 22 tipos (ver prefixos em `_TEMPLATES`) |
| categoria / subcategoria | sim | códigos da taxonomia; a nota deve estar na pasta correspondente |
| fabricante, familia, modelo, revisao_hardware, versao_firmware | não | quando aplicável; `fabricante` como `[[link]]` |
| tags | sim | minúsculas, sem acento, `a-z0-9/_-` |
| relacionados | sim | lista de `[[links]]` |
| fontes | sim | ids `SC-FNT-*`; vazio só em `rascunho` |
| criado / revisado | sim | `AAAA-MM-DD` (revisado vazio se nunca revisado) |
| validacao | sim | `rascunho` · `a_validar` · `documentado` · `testado_laboratorio` · `validado_campo` |
| revisor | sim | pode ser vazio enquanto rascunho |
| confidencialidade | sim | `publico` · `interno` (padrão) · `confidencial` · `restrito` |
| ciclo_vida | sim | `nao_aplicavel` · `desconhecido` · `ativo` · `descontinuacao_anunciada` · `legado` · `obsoleto` |
| template_versao | sim | inteiro |

## Duas dimensões independentes
- **validacao** = confiança no *conteúdo da nota* (quem conferiu, com qual fonte/ensaio).
- **ciclo_vida** = situação do *produto/tecnologia* no mercado. “Legado/obsoleto” **nunca** autoriza apagar a nota: ela passa a servir de referência histórica.
Exemplo conceitual (não é dado real): uma nota pode estar `validacao: documentado` e `ciclo_vida: legado` ao mesmo tempo.
