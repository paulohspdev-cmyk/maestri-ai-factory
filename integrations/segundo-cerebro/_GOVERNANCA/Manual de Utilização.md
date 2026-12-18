# Manual de Utilização

## Abrir
Obsidian → *Abrir cofre* → `<VAULT>` (nome exibido: Segundo Cérebro). Comece em [[00 Início]].

## Navegar e pesquisar
- Categorias: links no Início ou a barra lateral (pastas numeradas 00–31, 99; pastas `_` são administrativas).
- Busca: `Ctrl+Shift+F`. Operadores úteis: `tag:#moc`, `path:09_MIKROTIK`, `[tipo:equipamento]`, `[validacao:rascunho]`.
- Índices: Bases em `_INDICES` (todas as fichas, equipamentos, fabricantes, manuais, protocolos, projetos, procedimentos, normas, fontes).
- Grafo e backlinks: painel direito; Canvas para mapas visuais.

## Criar uma ficha (fase de alimentação futura)
1. `python -I _FERRAMENTAS\sc\sc.py duplicados` e busca por título/modelo: já existe?
2. `python -I _FERRAMENTAS\sc\sc.py nova-nota TIPO "Título" --cat NN --sub SS --apply` (gera id e usa o template).
3. Preencha metadados e seções; cite fontes (`_FONTES`); mantenha `validacao: rascunho` até haver evidência.
4. Rode `sc.py saude` e corrija avisos.

## Rotina de manutenção
- Semanal: `sc.py saude` (relatório em `_QUALIDADE/relatorios`), `sc.py backup`.
- Mensal: `sc.py restaurar-teste`, `sc.py segredos --ferramentas`, revisar `_REVISAO`, `Pendentes de Validação.base`.
- Nunca guarde senhas/tokens/dados de clientes; use placeholders.

## Cobertura e lacunas
`python -I _FERRAMENTAS\sc\sc.py cobertura` valida o registro `_GOVERNANCA/cobertura/cobertura.json`; com `--apply` grava a matriz e as lacunas em `_QUALIDADE/cobertura/`. Processo e mapa das seções P24–P33: pasta `_GOVERNANCA/cobertura`.

## Recuperação
Arquivo apagado: lixeira local do Obsidian (`.trash`) → File Recovery → backup versionado (`<BACKUPS>`) → histórico Git (estrutura/notas). Ver [[Plano de Backup e Restauração]].
