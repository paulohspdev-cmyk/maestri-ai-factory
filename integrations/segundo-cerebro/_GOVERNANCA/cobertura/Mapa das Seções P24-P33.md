# Mapa das Seções P01–P33 do Prompt (e áreas adicionais X01–X07)

**Aviso de numeração.** `P24`–`P33` são seções do prompt de escopo, **não** categorias do vault. As 33 categorias físicas (`00`..`31` e `99`) mantêm a numeração original. Exemplo: a categoria física `24` é *Normas e Regulamentos*; o assunto de motores é a seção `P24`. Por isso toda referência a seção usa o prefixo **P**.

Fonte de verdade do escopo: `cobertura.json` (nesta pasta). Este documento é a visão legível. Nada aqui é ficha técnica: nomes de fabricantes, famílias e tecnologias são **sementes de pesquisa**.

| Seção | Assunto | Destino físico (categoria.sub) | Prioridade |
|---|---|---|---|
| P24 | Motores, servomotores e acionamentos | 05.06 Acionamentos e IO, **05.07 Motores e Servomotores**, **05.08 Motion Control e Multieixos**, 02.03 Inversores e Partidas, 04.04 Motores e Alternadores | alta |
| P25 | Redes industriais e motion control | 07.02 Fieldbus e Ethernet Industrial, 07.01 Modbus, **07.06 Sincronização, Redundância e TSN**, 07.05 Meios Físicos, 08.04 Segmentação | alta |
| P26 | Fabricantes industriais completos | 31.01 Fabricantes (hierarquia abaixo), 05.01/05.03/05.04, 06.01, 25.04 | alta |
| P27 | Proteção elétrica e sistemas de potência | 03.01, 03.02, 03.04, 03.05, **03.06 Comunicação de Subestação**, **03.07 Disjuntores, Religadores e Seccionadoras**, 04.01, 04.03 | alta |
| P28 | Energia solar e renováveis | 18.01–18.04, **18.05 Monitoramento e Integração**, **18.06 Recarga de Veículos Elétricos**, 10.04 | média |
| P29 | Casa inteligente e automação predial | **19.04 Casa Inteligente e Predial**, 19.03, 11.05, 11.03, 07.04 | média |
| P30 | Robótica, CNC e manufatura | **05.09 Robótica, CNC e Manufatura**, 05.08, 20.03, 27.02 | média |
| P31 | Pneumática, hidráulica e mecânica | **05.10 Pneumática, Hidráulica e Mecânica**, 06.03, 30.01 | média |
| P32 | CFTV, acesso e segurança eletrônica | 19.01, 19.02, 19.03 | média |
| P33 | Auditoria de abrangência | `01.04 Cobertura e Lacunas` + esta pasta + `sc cobertura` | processo |

Em **negrito**: subcategorias criadas de forma aditiva (11 subpastas e MOCs). Nenhuma categoria foi renomeada, renumerada ou movida; o limite de 2 níveis continua.

## Hierarquia de fabricante (P26)
`fabricante > segmento > família > modelo > variante > acessórios > software > documentação > ciclo de vida`
- Fabricante e família: uma nota cada (`fabricante`, `equipamento`), na categoria 31.01 ou na categoria técnica, ligadas por `relacionados`.
- Variante, acessório, software e documentação: notas próprias (`equipamento`, `software`, `manual`) ligadas à família. O estado do produto fica em `ciclo_vida`, nunca em `validacao`.
- Fabricante nacional ou internacional fora da lista entra pelo processo de auditoria (P33).

## Convenção de tags de cobertura
`area/p24`, `fab/<slug>`, `tec/<slug>`, `tipo/<slug>` (minúsculas, sem acento, hífen). São estas tags que o comando `sc cobertura` conta. Ficha sem as tags não conta como cobertura.

## Regras específicas por seção
- **P27**: toda ficha futura declara se o conteúdo é projeto, simulação, ensaio ou aplicação em instalação real. Ajustes de proteção e operações críticas exigem revisão técnica responsável. Nenhum ajuste de proteção é apresentado como recomendação.
- **P25/P24 (OT)**: somente offline e simulação; sem comando a equipamento real (regra do projeto).
- **P28**: compatibilidade de integração sempre validada por modelo; "compatível" sem fonte e modelo não é aceito.
- **P29/P32**: controle local e funcionamento offline são requisitos de cada ficha de solução; biometria e reconhecimento só em uso autorizado; dados pessoais nunca entram no vault (R10, R11).
- **Fabricantes** aparecem em mais de uma seção (ex.: WEG, Siemens, ABB). Há **uma** ficha de fabricante; as seções apenas a referenciam.

## Áreas adicionais autorizadas (X01–X07)
Autorizadas pelo proprietário por serem relevantes ao Segundo Cérebro. Mesmo mecanismo das seções P (destino físico existente, sem nova pasta de nível 1).

| Área | Assunto | Destino | Prioridade | Observação |
|---|---|---|---|---|
| X01 | Climatização, HVAC e BMS predial | 19.04 | média | base de P29 (BACnet, Modbus, KNX) |
| X02 | Segurança de máquinas e funcional (documental) | 24.04, 05.05 | alta | só documental e offline; sem alteração de função de segurança em equipamento real |
| X03 | Identificação industrial e rastreabilidade | 06.01 | média | RFID, códigos; liga ao MES (P30) |
| X04 | Água, saneamento e utilidades | 10.05, 05.04 | média | telemetria/SCADA só offline ou simulação |
| X05 | Qualidade de energia e medição avançada | 02.04, 03.05 | média | complementa P27 e P28 |
| X06 | Elevação, movimentação de cargas e portões industriais | 05.07 | baixa | segurança funcional em X02 |
| X07 | Redes sem fio industriais | 08.05, 10.01 | média | complementa P25 |

Itens iniciais dessas áreas são **sementes do Maestro** (não vieram do prompt) e exigem validação na primeira pesquisa.

## Seções P01–P23: o que está e o que falta
- **P01–P16** são as seções de projeto do prompt original (missão, estrutura, templates, MCP, testes…). Entram na matriz como `projeto`, mapeadas ao artefato que as atende.
- **P17–P23: o texto não está disponível nesta sessão.** Ficam `nao_disponivel` e **NÃO VERIFICADAS**; `sc cobertura` emite o aviso COB09 até que o texto seja colado e mapeado. Nada foi inventado para preenchê-las.
- A base de cobertura continua sendo as 33 categorias do mapa original (seção 2 da matriz): as 102 subcategorias sem área de seção estão cobertas apenas por esse mapa.

## Medição por família de produtos
- Registro: `fabricantes[].familias[]` (sementes iniciais: SIPROTEC, Relion, FusionSolar, Tapo, VIGI).
- Ficha: nota `equipamento` com tag `fab/<slug>` e campo `familia` preenchido.
- `sc cobertura` informa por fabricante: famílias registradas, com ficha e **fora do registro** (COB12, deriva); equipamento com fabricante e sem `familia` gera COB11 (info).
