# LEIA-ME dos Templates

Guia oficial dos modelos de notas da pasta `_TEMPLATES` do **Segundo Cérebro**, alinhado a `[[Esquema de Metadados]]` (`_GOVERNANCA/esquema.json`, versão 1) e `[[Regras do Vault]]`.

## Como criar uma nova nota
1. **Via CLI (recomendado — gera `id` Crockford Base32 único automaticamente)**:
   `python -I "_FERRAMENTAS/sc/sc.py" nova-nota <tipo> "Título da Nota" --cat NN --sub SS --apply`
2. **Via Obsidian**: comando *Templates: inserir modelo* (pasta `_TEMPLATES`), seguido de criação da nota com `sc.py nova-nota <tipo> "Título" --cat NN --sub SS --apply` (gera o id; `sc.py newid <tipo>` só mostra prévia, a reserva exige `--apply`) e preenchimento de `categoria`/`subcategoria` coerentes com a pasta onde a nota está salva (**R07**).
3. **Via MCP / Agentes**: `sc_localizar_template(tipo)` e envio exclusivo como proposta em `_REVISAO/` via `sc_propor_alteracao` (agentes nunca gravam direto nas categorias).

## Mapa de tipos, prefixos e arquivos (22 tipos do esquema)

| Tipo (`tipo`) | Prefixo de `id` | Arquivo em `_TEMPLATES` | `ciclo_vida` inicial | Quando usar |
|---|---|---|---|---|
| `equipamento` | `SC-EQP-*` | `[[Template - Equipamento\|Template - Equipamento.md]]` | `desconhecido` | Documentar hardware físico (controladores, relés, ativos de rede, módulos, conversores e unidades remotas). |
| `fabricante` | `SC-FAB-*` | `[[Template - Fabricante\|Template - Fabricante.md]]` | `nao_aplicavel` | Cadastrar empresa fabricante ou desenvolvedora oficial de equipamentos, instrumentos ou softwares. |
| `software` | `SC-SOF-*` | `[[Template - Software\|Template - Software.md]]` | `desconhecido` | Documentar sistemas operacionais, ambientes de engenharia, plataformas supervisórias, serviços ou aplicativos técnicos. |
| `protocolo` | `SC-PRO-*` | `[[Template - Protocolo\|Template - Protocolo.md]]` | `desconhecido` | Documentar protocolos de comunicação industrial, de redes, de telemetria ou de sincronismo. |
| `norma` | `SC-NOR-*` | `[[Template - Norma\|Template - Norma.md]]` | `desconhecido` | Catalogar normas técnicas nacionais ou internacionais, regulamentos e procedimentos de concessionárias. |
| `funcao_ansi` | `SC-ANS-*` | `[[Template - Função ANSI\|Template - Função ANSI.md]]` | `nao_aplicavel` | Documentar funções padronizadas de proteção, supervisão e controle elétrico por código numérico. |
| `instrumento` | `SC-INS-*` | `[[Template - Instrumento\|Template - Instrumento.md]]` | `desconhecido` | Documentar instrumentos de medição, calibração, ensaio elétrico, certificação de rede ou bancada eletrônica. |
| `ferramenta` | `SC-FER-*` | `[[Template - Ferramenta\|Template - Ferramenta.md]]` | `desconhecido` | Documentar utilitários de linha de comando, analisadores, simuladores leves ou ferramentas auxiliares de engenharia. |
| `erro` | `SC-ERR-*` | `[[Template - Erro\|Template - Erro.md]]` | `nao_aplicavel` | Catalogar códigos de falha, alarmes recorrentes ou mensagens de erro específicas e seu diagnóstico validado. |
| `procedimento` | `SC-PRC-*` | `[[Template - Procedimento\|Template - Procedimento.md]]` | `nao_aplicavel` | Padronizar roteiros passo a passo de configuração, ensaio, comissionamento, backup ou manutenção controlada. |
| `codigo` | `SC-COD-*` | `[[Template - Código\|Template - Código.md]]` | `nao_aplicavel` | Guardar trechos reutilizáveis de código, consultas, automações ou blocos lógicos auditados e sem credenciais. |
| `projeto` | `SC-PRJ-*` | `[[Template - Projeto\|Template - Projeto.md]]` | `nao_aplicavel` | Documentar arquiteturas de referência, modelos de engenharia ou projetos técnicos anonimizados. |
| `laboratorio` | `SC-LAB-*` | `[[Template - Laboratório\|Template - Laboratório.md]]` | `nao_aplicavel` | Registrar bancadas, simulações e experimentos controlados que servem de evidência para testado_laboratorio (R06). |
| `vulnerabilidade` | `SC-VUL-*` | `[[Template - Vulnerabilidade\|Template - Vulnerabilidade.md]]` | `nao_aplicavel` | Registrar avisos de segurança, falhas catalogadas em produtos técnicos e respectivas medidas de mitigação defensiva. |
| `manual` | `SC-MAN-*` | `[[Template - Manual\|Template - Manual.md]]` | `nao_aplicavel` | Catalogar manuais de usuário, folhas de dados, guias de instalação, notas de aplicação ou catálogos técnicos. |
| `experiencia_campo` | `SC-EXP-*` | `[[Template - Experiência de Campo\|Template - Experiência de Campo.md]]` | `nao_aplicavel` | Registrar ocorrências reais saneadas e lições aprendidas em campo que comprovam validado_campo (R06). |
| `solucao` | `SC-SOL-*` | `[[Template - Solução de Integração\|Template - Solução de Integração.md]]` | `desconhecido` | Solução reutilizável de integração/conexão (gateway, conversão de protocolo, telemetria): arquitetura, compatibilidade, segurança, testes e diagnóstico. |
| `checklist` | `SC-CHK-*` | `[[Template - Checklist\|Template - Checklist.md]]` | `nao_aplicavel` | Estruturar listas de verificação para inspeção, pré-energização, aceite (FAT/SAT), cibersegurança ou manutenção. |
| `calculadora` | `SC-CAL-*` | `[[Template - Calculadora\|Template - Calculadora.md]]` | `nao_aplicavel` | Documentar fórmulas de engenharia, dimensionamentos, conversões de grandezas e scripts/planilhas de cálculo. |
| `registrador_modbus` | `SC-MOD-*` | `[[Template - Registrador Modbus\|Template - Registrador Modbus.md]]` | `desconhecido` | Mapear tabelas de pontos e registradores de um equipamento e versão de firmware específicos. |
| `fonte` | `SC-FNT-*` | `[[Template - Fonte\|Template - Fonte.md]]` | `nao_aplicavel` | Registrar em _FONTES uma referência primária (manual, norma, boletim, artigo ou página oficial) citada por fichas via SC-FNT-*. |
| `moc` | `SC-MOC-*` | `[[Template - MOC\|Template - MOC.md]]` | `nao_aplicavel` | Criar Mapas de Conhecimento (MOCs) temáticos ou índices navegáveis em 01_MAPAS_DE_CONHECIMENTO ou nas categorias. |

## Modelo administrativo adicional

| Finalidade | Identificador | Arquivo em `_TEMPLATES` | Onde salvar | Quando usar |
|---|---|---|---|---|
| Governança / ADR | `ADR-NNN` (administrativo) | `[[Template - Registro de Decisão\|Template - Registro de Decisão.md]]` | `_GOVERNANCA/` | Registrar decisões arquiteturais, alterações de esquema, avaliação de plugins e regras de curadoria. |

## Regras essenciais de preenchimento
- **Frontmatter completo**: manter todos os 21 campos na ordem exata de `_GOVERNANCA/esquema.json`. Campos opcionais não aplicáveis permanecem vazios (`""`), nunca removidos.
- **Identificador (`id`)**: formato `SC-AAA-XXXXXXXX` aleatório, imutável e nunca derivado do título (**R01**). Deixar vazio apenas no template bruto.
- **Unicidade e nome de arquivo**: o título deve ser idêntico ao nome do arquivo sem caracteres reservados (**R03**) e único em todo o cofre (**R02**).
- **Validação vs. Ciclo de Vida**: `validacao` mede a confiança no *conteúdo da nota* (`rascunho` inicial); `ciclo_vida` descreve a situação comercial/técnica do *produto ou tecnologia*.
- **Fontes e evidências**: sair de `rascunho` exige `fontes` (`SC-FNT-*`), `revisor` e `revisado` (**R05**); `testado_laboratorio` e `validado_campo` exigem vínculo em `relacionados` para nota de `laboratorio` ou `experiencia_campo` (**R06**).
- **Segurança e rigor**: nunca registrar senhas, chaves, tokens, endereços reais ou dados de clientes (**R10**); marcar explicitamente qualquer valor sintético (**R12**).

> Não preencher valores críticos sem fonte oficial e validação aplicável.
