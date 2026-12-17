# Windows rápido: método por capacidade, não apenas Windows MCP

## Ordem preferencial
| Prioridade | Método | Quando usar |
|---|---|---|
| 1 | CLI/SDK/API/import-export oficial do fabricante | gerar/editar projetos offline, lotes, validar e compilar; interface estruturada e reproduzível |
| 2 | Arquivos de projeto documentados, scripts PowerShell/Python/C#/Node | criar/editar formatos permitidos, validar schema, abrir processo via Start-Process; não alterar binário proprietário às cegas |
| 3 | Microsoft UI Automation (UIA) / Win32, pywinauto | clicar/invocar por AutomationId/nome, selecionar árvore, ler propriedades sem screenshot a cada ação, quando editor expõe elementos |
| 4 | Maestri Computer Use | GUI que o motor suporta, pedir controle quando canvas exigir; validar versão e comportamento |
| 5 | Windows MCP local | quando API/CLI/UIA/Computer Use não resolve; snapshots, ações e verificação; use uma sessão dedicada |
| 6 | Bloqueio humano | quando licença, tecnologia, controle inacessível ou modo seguro não foi comprovado |

A ordem é hipótese para benchmark (não garantia de velocidade). Para abrir programas, use caminho executável aprovado/Start-Process ou CLI nativa em vez de buscar menus por screenshot. Para automação de interface, redija roteiro reproduzível com seletor estável e assert pré/pós, não coordenadas cegas. UIA/Win32 pode não ver canvas customizado; nesse caso prefira formato SDK/API, use Computer Use/MCP com autorização ou pare. Para navegador use Playwright e DOM/locators; para Android CLI Gradle, ADB apenas em emulador autorizado, não GUI genérica. 

## IHM/PLC: caso de engenharia
Exemplo **condicional**: TIA Portal Openness V20 documenta importação/exportação de telas de projeto HMI com restrições de tipo de dispositivo. Isso é API de engenharia offline, não conexão ao controlador. Não assuma que o equipamento/versão do proprietário é Siemens nem que está licenciado. Outros fabricantes têm mecanismos diferentes; identifique software e versão, consulte documentação oficial, use projeto de teste isolado. Nunca conectar PLC/rede industrial, baixar projeto para dispositivo, modo online, force, alteração de segurança funcional ou atuação física. Prototipagem web não é entrega nativa; rotule.

## Smoke seguro por método
1. Rode Test-WindowsAutomation.ps1 (inventário). Verifique executáveis, versões, licenças e suporte do app; nunca imprimir dados privados.
2. Escolha app inofensivo e pasta de teste autorizados. Use arquivo fictício: criar, editar, salvar, reabrir e conferir hash/conteúdo. Para UIA/MCP, testar identificação da janela e controles, snapshot mínimo antes/depois. Não abrir programa de produção.
3. Se houver SDK/CLI, faça teste idêntico de import/export em projeto offline isolado. Se não houver, experimente UIA e Computer Use/MCP na ordem. No escopo IHM, somente tags sintéticas e visualização offline.
4. Repita 3 vezes, registre duração, ações bem sucedidas, falhas, chamadas/snapshots, uso real se observável e revisão. Uma execução não comprova confiabilidade. Escolha método com êxito 3/3, sem ações erradas; depois menor tempo/chamadas. Não invente métrica de tokens. Preencha .factory/WINDOWS-BENCHMARK.md.
5. Só então autorize Haiku operar roteiro simples e repetível. Se diálogo inesperado, mudança de janela, erro de confirmação ou estado desconhecido: pare; Maestro replaneja, Sonnet/Sol diagnostica quando apropriado. Não insistir com clicks. Teste capacidade por app e versão, não por ferramenta genericamente.
6. Não use automação repetitiva para ignorar licenças, senha, confirmação de segurança ou operar fora da cópia offline. Um AF-OperadorWindows por vez, conta e janela autorizadas. Use Maestri sem bypass de permissões. Windows MCP use stdio local se possível, configuração revisada e sem servidor público/persistente.

## Referências
- [UI Automation Microsoft](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-uiautomationoverview)
- [Start-Process PowerShell](https://learn.microsoft.com/pt-br/powershell/module/microsoft.powershell.management/start-process)
- [pywinauto backends](https://pywinauto.readthedocs.io/en/0.6.0/getting_started.html)
- [TIA Portal Openness V20 HMI](https://docs.tia.siemens.cloud/r/en-us/v20/tia-portal-openness-api-for-automation-of-engineering-workflows/export/import/importing/exporting-data-of-an-hmi-device/screens/importing-screens-to-an-hmi-device)
- [Maestri Computer Use](https://www.themaestri.app/en/docs/computer-use)
- [Windows MCP](https://github.com/CursorTouch/Windows-MCP)
- [Playwright locators](https://playwright.dev/docs/locators)
