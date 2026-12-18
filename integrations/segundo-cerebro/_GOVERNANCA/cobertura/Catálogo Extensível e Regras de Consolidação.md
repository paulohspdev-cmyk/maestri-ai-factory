# Catálogo Extensível e Regras de Consolidação (P21 e P22)

Implementado no registro `cobertura.json` e verificado por `sc cobertura`. Nada aqui é ficha técnica: o catálogo guarda **identidade, estado e relacionamentos**, não especificações.

## Identificador estável
Toda entidade (fabricante, tecnologia, tipo, ferramenta, solução, organização) tem `id` do tipo `FAB|TEC|TIP|FER|SOL|ORG-XXXXXXXX` (Crockford base32, aleatório, imutável, nunca reutilizado). Falta, formato inválido, prefixo errado ou duplicidade = erro COB15. Entrada nunca é apagada: ferramenta removida ou substituída muda de `estado_manutencao` e aponta `substituido_por`.

## Campos de cada ferramenta (P21)
id, nome oficial, aliases, áreas, destino (categoria.sub), mantenedor, site do projeto, repositório, licença, plataformas, versão, dependências, estado de manutenção (`ativo|legado|substituido|removido|descontinuado|desconhecido`), risco (`baixo|medio|alto|critico|nao_avaliado`), confidencialidade, integrações, estado de cobertura, data da futura revisão, domínio de uso e exigência de autorização. Campos vazios significam “ainda não pesquisado”; licença, versão e dependências **não foram preenchidas** (sem fonte aberta item a item).

## Separação de domínios (P22)
Cada ferramenta tem `dominio`: `conhecimento_geral`, `defesa`, `teste_autorizado`, `laboratorio` ou `operacao_industrial_real`.
- Ferramenta que exige autorização só pode estar em `teste_autorizado` ou `laboratorio`; **nunca** em `operacao_industrial_real` (COB16).
- Toda ferramenta de P17/P18 precisa de domínio (COB16).
- `operacao_industrial_real` só é aceito para ferramenta com entrada explícita (id existente + motivo) em `ferramentas_permitidas_em_operacao_real` (vazia por padrão), e **nunca** para item do catálogo Kali ou de P17.1–P17.5, mesmo na lista. Como o registro não pode provar a natureza de uma ferramenta por si, a classificação continua exigindo revisão humana; a regra só impede os caminhos de contorno por declaração.
- Exceções de colisão de identidade (`colisoes_permitidas`) exigem nome, pelo menos 2 tipos de entidade válidos e motivo não vazio (COB19).
- Domínios dos itens do Kali são **provisórios** (`dominio_provisorio`), definidos por regra conservadora a partir do metapacote; revisar na pesquisa.
- Nesta fase: não instalar, não executar, não criar payloads, não testar redes reais, não varrer equipamento industrial em produção.

## Catálogo vivo do Kali
`coleta_kali` registra data, páginas lidas e metapacotes. Em 2026-12-18: 778 itens do catálogo oficial `kali.org/tools/all-tools` (extração por modelo resumidor, **não conferida item a item**; `nome` = slug), 388 com metapacote `kali-tools-*`, 33 fundidos com ferramentas listadas no prompt, 745 novos. Inclui pacotes de apoio (curl, git, zsh, tzdata…) marcados como `pacote_de_apoio_do_catalogo_kali`. Reexecutar a coleta periodicamente; item que sumir do catálogo vira `removido`, não é apagado.

## Soluções de integração (P20)
15 soluções (serial→Ethernet, Modbus→MQTT, OPC UA→MQTT, CAN→Ethernet, SCADA→banco de dados, CLP→web/Android etc.) com 12 dimensões previstas (arquitetura, equipamentos, compatibilidade, interfaces, versões, código, bibliotecas, configuração, segurança, testes, desempenho, diagnóstico), todas `nao_iniciado`. Notas futuras usam o tipo `solucao` (template `Template - Solução de Integração`).

## Índices e relacionamentos
`_QUALIDADE/cobertura/Catalogo de Ferramentas e Solucoes.md` (ids, domínio, manutenção, risco, cobertura, componentes das soluções, ferramentas removidas/substituídas) e a Matriz Mestra. Tags de ficha: `area/p17-1` (ponto vira hífen), `fab/`, `tec/`, `tipo/`, `fer/`, `sol/`.
