# Auditoria Sistemática de Abrangência (P33)

Objetivo: não depender de lembrar cada fabricante ou tecnologia. A cobertura é medida contra um **registro explícito** (`cobertura.json`) e o registro é ampliado por um **processo repetível** de descoberta. Nesta fase só existem estrutura e processo; nenhuma ficha técnica e nenhum documento são importados.

## Ciclo (trimestral, ou quando uma área nova entra)
1. **Descobrir** por camadas, da mais oficial para a menos:
   - normalização e regulação (IEC, ISO, IEEE, ABNT, INMETRO, ANEEL, ONS);
   - associações de protocolo e de ecossistema (lista em `cobertura.json` → `fontes_de_descoberta`);
   - catálogos e portais oficiais de fabricantes; bases de certificação;
   - ecossistemas open source (repositórios oficiais);
   - diretórios técnicos e avisos de ciclo de vida.
2. **Registrar candidatos** em `cobertura.json` (área, fabricante, família, tipo, tecnologia, norma). Candidato novo entra como `candidatas` ou item de área com estado `nao_iniciado`. Registrar a fonte de descoberta como nota `fonte` quando for usada (a URL/versão/data vão na nota, não aqui).
3. **Classificar**: destino físico (categoria.sub), prioridade, risco (OT, proteção, dados pessoais).
4. **Medir**: `python -I _FERRAMENTAS/sc/sc.py cobertura --apply` gera `_QUALIDADE/cobertura/Matriz Mestra de Cobertura.md` e `Lacunas e Prioridades.md`.
5. **Priorizar** pesquisa futura (critérios abaixo) e propor lotes ≤ 20 fichas, conforme o Guia de Alimentação Futura.
6. **Revisar**: curador propõe; auditor independente confere; proprietário aprova mudanças de prioridade e novas áreas. Agente nunca aprova a própria lista.

## Matriz de cobertura
Matriz **mestra única** (`_QUALIDADE/cobertura/Matriz Mestra de Cobertura.md`): seções P01–P33, categorias físicas × áreas, áreas, fabricantes com famílias, tecnologias, tipos, organizações, pendências de verificação e resultado da auditoria. Eixos: **área × fabricante × família × tipo × tecnologia**; cada célula traz fichas e a melhor `validacao`. Família é medida pelo campo `familia` das notas `equipamento` (ver Mapa). Estados do registro: `nao_iniciado`, `mapeado`, `em_pesquisa`, `fichado`, `revisado`.

## Critérios de prioridade (proposta do Maestro; o proprietário pode reordenar)
1. Consequência de erro: proteção elétrica, OT e segurança antes de conveniência.
2. Dependência: base antes do topo (redes e protocolos antes de integrações; fabricante antes de modelo).
3. Uso real do proprietário (campo) e disponibilidade de fonte oficial.
4. Obsolescência: legado com base instalada grande sobe; produto sem suporte e sem base fica `99`.

Ordem inicial: **alta** = P25, P24, P26, P27; **média** = P28, P30, P31, P29, P32. Candidatas C01–C07 aguardam decisão do proprietário.

## Lacunas
Lacuna = item do registro sem ficha. O relatório lista por prioridade. Lacuna de **estrutura** (item sem destino físico adequado) deve virar proposta de subcategoria aditiva, nunca renumeração.

## Limites
- Registro ≠ verdade técnica: um nome no registro não afirma que o produto existe, é atual ou compatível.
- Descoberta online usa só fontes públicas; nada confidencial sai do vault para busca (R11).
- Cobertura alta não é qualidade alta: a qualidade continua em `validacao` e nos relatórios de saúde.

## Auditoria de consistência automática (`sc cobertura`)
COB01 versão/leitura/tipos; COB14 publicação dos relatórios; COB15 ids; COB16 domínio × autorização e campos do catálogo; COB17 substituição; COB18 componentes de solução; COB19 colisão entre tipos de entidade; COB02 área duplicada; COB03 destino inexistente ou prioridade inválida; COB04 área inexistente em entidade; COB05 **duplicidade/ambiguidade** de nome ou alias (mesma entidade escrita de dois jeitos); COB06 entidade sem área; COB07 verificação pendente; COB08 seções P01–P33 incompletas; COB09 seção sem texto; COB10 tag de ficha fora do registro; COB11 equipamento sem família; COB12 família fora do registro; COB13 área sem itens. Em 2026-12-18 a primeira auditoria achou 17 fabricantes citados em mais de uma área e sinônimos (Schneider/Schneider Electric, Mitsubishi/Mitsubishi Electric, Rockwell/Allen-Bradley, linhas SIPROTEC/Relion/Tapo/VIGI/FusionSolar tratadas como entidades); foram consolidados no registro v2 (106 fabricantes, 5 famílias semente).

## Verificação de nomes e fontes (2026-12-18) — primeira passada, retrato histórico (superado pelo bloco “Consolidação P17–P23” abaixo)
Método: triagem por agentes (conhecimento prévio, poucas buscas) **mais** checagem determinística: acesso HTTP público ao site informado e correspondência do nome no título, domínio ou corpo. Resultado: 147 entidades `confirmado_site`; 1 `confirmado_catalogo` (Pextron, identidade por catálogo do fabricante; site não acessado); 14 `sem_site` (conceitos); **11 `divergente`** (o site é da organização responsável, não do item) e **44 `site_inacessivel`** (bloqueio 403/429, erro de certificado ou rede). Estes 55 estão **pendentes de verificação manual**; não foram contornados (sem disfarce de navegador nem TLS desligado). `confirmado_site` prova que o domínio responde e cita o nome, **não** prova razão social, ciclo de vida nem compatibilidade.
Achados relevantes da triagem (a confirmar em fonte oficial): Connectivity Standards Alliance é a antiga Zigbee Alliance; DALI Alliance é a marca da DiiA; Hanwha Vision era Hanwha Techwin; Deep Sea Electronics pertence à Generac; B&R pertence à ABB; Tapo e VIGI são marcas da TP-Link; ROS no registro é o ROS 1 (ROS 2 é entrada própria); Ethernet APL: o identificador de norma não foi confirmado; Hikvision e Dahua sofrem restrições regulatórias em alguns países (considerar na seleção de soluções).

## Consolidação P17–P23 (2026-12-18)
Registro: 34 áreas, 143 fabricantes (112 famílias semente), 116 tecnologias, 265 tipos, 830 ferramentas, 15 soluções, 30 organizações. Verificação: 232 `confirmado_site`, 778 `listado_catalogo_oficial_kali`, 1 `confirmado_catalogo`, 280 conceitos, 26 sem site; **64 `site_inacessivel`, 16 `divergente` e 2 `nao_confirmado` pendentes de verificação manual** (sem disfarce de navegador nem TLS desligado).
Achados: EBYTE e Chengdu Ebyte são a mesma entidade (CDEBYTE); PUSR, USR IOT e Jinan USR são uma só; no site oficial da Kinco os controladores de movimento aparecem como AK84X e AK81XM (o prompt dizia AK840 e AK810); **KincoBuilder e Kinco DTools não foram encontrados** (só DToolsPro, KincoServo Pro e EdgeAccess2); 70 famílias Kinco listadas no menu do site (atuais; legado só via revendedores, não registrado); famílias de módulos celulares com catálogos parciais (SIM800/SIM900 só como “compatível com”; EP da Quectel não visto); Teltonika (Lituânia), Weintek e Moxa (Taiwan) não são chineses; 10 fabricantes e 4 alternativas OT foram **sugeridos pelo Maestro** e marcados para aprovação. O validador (COB16) pegou 3 inconsistências da triagem (Searchsploit, Netcat e Ncat exigiam autorização com domínio defensivo); foram reclassificados para `teste_autorizado` como valor provisório. A regra impede a combinação inválida; **não** decide o domínio correto de cada ferramenta.
A revisão independente achou também 8 colisões de identidade entre tipos de entidade (ex.: Metasploit como tecnologia e ferramenta): consolidadas (COB19); ONVIF (organização × padrão) ficou em `colisoes_permitidas` com motivo.
