# Qualidade de código: detecção, testes, triagem e gate

A fábrica V4 inclui auditoria local e gate de qualidade com evidências ligadas ao fingerprint do inventário textual. **Nenhuma ferramenta prova que um programa está correto.** A análise estática gera candidatos; a revisão contra requisitos e testes reais é indispensável.

## Catálogo de ferramentas

| Problema | Ferramentas / método |
|---|---|
| Sintaxe, lint, imports/variáveis não usados | [Ruff](https://docs.astral.sh/ruff/), [ESLint](https://eslint.org/docs/latest/use/command-line-interface.html), compilador |
| Tipos e contratos | TypeScript tsc, mypy/pyright, compiladores, testes de contrato |
| Código morto, dependências/exports sem uso | [Knip](https://knip.dev/), [Vulture](https://github.com/jendrikseipp/vulture); análise de entrypoints, reflexão e uso dinâmico |
| Duplicação | [jscpd](https://github.com/kucherenko/jscpd), [SonarQube](https://docs.sonarsource.com/sonarqube-community-build/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates) |
| Complexidade, excesso de responsabilidades | análise AST, Ruff C90 (quando configurado), [Detekt](https://detekt.dev/docs/gettingstarted/gradle/), SonarQube e revisão humana |
| Erro de lógica, concorrência, casos limite | teste unitário/integração/contrato/E2E, invariantes, revisão independente |
| Teste fraco ou sem assert | cobertura de ramos, [Stryker mutation tests](https://stryker-mutator.io/docs/), mutmut |
| Segurança e credenciais | [Gitleaks](https://github.com/gitleaks/gitleaks) com saída redigida, Semgrep com regras locais, revisão de autorização; auditoria de dependências só em rede autorizada |
| Android | [Android Lint](https://developer.android.com/studio/write/lint), Detekt, Gradle test/build, emulador |
| IHM/PLC | compilação e testes de simulador offline do fabricante, revisão de domínio; tool web não valida projeto industrial binário |

A lista é de alternativas, não exigência de instalar tudo. Confirme stack e versão, escolha comandos adequados. Não execute npx/uvx/Gradle wrapper para baixar dependência sem aprovação, nem use scanners em terceiros ou serviços cloud sem autorização. Não use --fix automático, baseline/supressão para esconder problemas ou métricas artificiais. O SonarQube é opcional (requer infraestrutura/configuração própria); sua referência de gates de novo código usa cobertura 80% e duplicação até 3%, não adotamos esses números como regra universal.

## 1. Auditar sem dependências
Em projeto gerado:
```powershell
python .factory/scripts/quality_audit.py --root .
```
Scanner próprio, sem importar ou executar código. Identifica sintaxe Python inválida, statement após saída incondicional, condição constante, redefinition, função vazia/longa/complexa, exceções ignoradas, assertion literal verdadeira, marcadores de merge, possíveis marcadores de chave privada (sem conteúdo), TODO/FIXME e clones aproximados de seis linhas textuais. Ignora diretórios de dependência/build/ferramentas, symlinks, formatos não selecionados e arquivos minificados/gerados conhecidos. Inventário tem limite de 10 mil arquivos e 1 MB por arquivo; omissão por limite/erro torna auditoria incompleta. Reporta no máximo 60 candidatos a clones, sem copiar os trechos originais. Não detecta todos os tipos/linhagens, não encontra automaticamente todos os módulos mortos nem verifica regras de negócio.

## 2. Gate de qualidade específico por stack
```powershell
python .factory/scripts/quality_gate.py plan --profile web-js --profile typescript
python .factory/scripts/quality_gate.py init --profile web-js --profile typescript
python .factory/scripts/quality_gate.py audit
python .factory/scripts/quality_gate.py evaluate
```
Perfis: static-site, web-js, typescript (junto de web-js), python, android, industrial-offline. Pode combinar perfis (ex.: SaaS web + Python). `plan` lista verificações e exemplos e detecta executáveis PATH/node_modules, sem executá-los. `init` cria estado sem sobrescrever. `audit` roda o auditor, grava relatório e resultado no estado local. `evaluate` impede READY_FOR_REVIEW enquanto houver verificação obrigatória ausente, bloqueada, falha ou desatualizada. Um check opcional explicitamente FAIL também impede aceite; Não invente PASS quando uma ferramenta estiver indisponível.

Após executar uma ferramenta autorizada e registrar saída em um arquivo **não vazio dentro do projeto**, registre:
```
python .factory/scripts/quality_gate.py record lint-js --status PASS --by Auditor --evidence .factory/QA-lint.md --note "ESLint executou sem erros"
python .factory/scripts/quality_gate.py record independent-review --status PASS --by Revisor --author Builder --evidence .factory/QA-review.md --note "Critérios e diff conferidos"
```
Exemplos ilustrativos: use resultados reais, não estes textos como evidência. O código verifica presença e hash de evidência, fingerprint de código/config selecionados e nome de autor distinto no review, **não interpreta todos os relatórios nem autentica identidades**. O Maestro usa também factoryctl review com conta distinta. Altere código e os checks antigos ficam STALE; reexecute. Assets e binários fora do inventário exigem hash/versão real do artefato separadamente. Um único Maestro/QA mantém o gate local para evitar escritas simultâneas; não é um controle de Git remoto. Gate READY_FOR_REVIEW não equivale a autorização de release.

## 3. Prática de teste e correção
1. Auditor independente registra achado, evidência arquivo/linha, status suspeito/confirmado, impacto, severidade e reprodução no contrato.
2. Test Engineer reproduz defeito com teste que falha antes da correção. Configure dados sintéticos e teste casos válidos, inválidos, limites, vazios, erros de rede local, concorrência quando pertinente e retorno de estado.
3. Executor corrige em WP com caminhos autorizados. Para clones, compare semântica, não só aparência. Para código morto, prove que não é API pública ou chamada dinâmica, e teste remoção.
4. QA reexecuta teste regressivo, lint, tipos, build, testes, cobertura/branches, E2E e gate; caso crítico sem execução permanece bloqueado. 
5. Revisor verifica falsos positivos, mudança de contrato, logs, degradação de UX e regressão. Não aprovar o próprio código.
6. Release entrega relatórios, limitações e instruções de execução. Nenhuma publicação automática.

## 4. Limites
A auditoria textual não cobre PLC binário nem prova segurança funcional. Para OT utilize exclusivamente cópias offline, sinais sintéticos, compilador e simulador isolados; nada de conexão física ou alterações de proteção. Se o formato não exportar fonte legível, reporte o limite e use evidências nativas autorizadas.

V8: [FERRAMENTAS-E-INSTALACAO.md](FERRAMENTAS-E-INSTALACAO.md) organiza instalação e smoke via tooling_plan.py; [DESIGN-E-UX.md](DESIGN-E-UX.md) acrescenta gate visual, acessibilidade web e desempenho quando aplicável. Para IHM selecione industrial-offline + ihm-ui, PLC somente industrial-offline.
