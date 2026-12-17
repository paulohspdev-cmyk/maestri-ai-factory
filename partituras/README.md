# Partituras originais da Maestri AI Factory

Arquivos JSON no formato 1 de `.maestripartitura`; representam a equipe, responsabilidades, notas e conexões. São modelos gerados e validados localmente, não exports obtidos por instalação real. Veja [procedimento de importação e teste](../docs/PARTITURAS.md).

| Partitura | Terminais iniciais | Uso |
|---|---|---|
| [00-smoke](00-smoke.maestripartitura) | Claude Maestro + Claude Revisor (smoke de comunicação) | Confirmar comunicação, sem construir |
| [01-fabrica-dinamica](01-fabrica-dinamica.maestripartitura) | Claude Maestro | Registrar 19 responsabilidades e recrutar por demanda |
| [02-saas](02-saas.maestripartitura) | Maestro + Claude Backend | Construir SaaS original |
| [03-site](03-site.maestripartitura) | Maestro + Claude Frontend | Construir site original |
| [04-android](04-android.maestripartitura) | Maestro + Claude Android | Criar app e testar no emulador |
| [05-ihm](05-ihm.maestripartitura) | Maestro + Claude IHM | Projeto offline com tags sintéticas |
| [06-plc](06-plc.maestripartitura) | Maestro + Claude PLC | Projeto offline e testes isolados |
| [07-qualidade](07-qualidade.maestripartitura) | Maestro + Claude AuditorCodigo | Auditoria estática e testes cruzados |
| [08-bootstrap](08-bootstrap.maestripartitura) | Maestro | Configurar e comprovar presets e automação |

[Pacote de nove partituras](Maestri-AI-Factory.maestripartituras). Para a primeira importação, importe individualmente o smoke; pacote em lote somente depois de revisar cada comando e testar o formato. Usar a partitura inicia seus terminais. Comandos portáteis `claude`, sem instalação, flags de bypass, chave, modelo obrigatório ou conta embutida. O Maestro recruta outros colegas conforme disponibilidade. Não se presume que os dois Codex estejam em contas distintas: resolva os presets locais antes de usar.

Regeneração: `python scripts/generate_partituras.py`. Validação: `python scripts/validate_partituras.py`. Não edite os JSON gerados manualmente; atualize os roles, catálogo ou gerador.

V6: selecione Sonnet no líder e builder. Recrute Haiku, Cursor e Antigravity por presets comprovados; Codex somente reserva. Smoke de comunicação Claude-Claude não comprova independência de revisão nem integração Cursor; teste cada perfil.

V7: nota COMUNICAÇÃO MÍNIMA em todos os modelos; consulte docs/COMUNICACAO.md.
