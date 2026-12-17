# Windows MCP — IHM/PLC e ferramentas gráficas

Assumimos **CursorTouch/Windows-MCP**, projeto público [README oficial](https://github.com/CursorTouch/Windows-MCP). Se você usa outro servidor MCP, descubra seus nomes/ferramentas e adapte. Não alegue integração sem smoke test no host.

## Instalação supervisionada
- Use um usuário Windows dedicado, sem privilégio administrativo, em estação/VM de desenvolvimento **isolada da rede OT**. Prefira snapshot/backup e diretório de laboratório. Não use sessão com projeto aberto de produção. Um agente conectado de cada vez.
- Verifique pré-requisitos e instalação de uv/uvx no README do fornecedor. Não execute instaladores não revisados. Após sua aprovação, registre via stdio no cliente autorizado. O primeiro uvx pode baixar dependências. Fixe versão revisada em uso continuado.
- Claude Code: `claude mcp add --transport stdio windows-mcp -- uvx windows-mcp serve` (escopo conforme sua configuração; revise `claude mcp add --help`; depois `claude mcp list` e /mcp).
- Codex: em configuração local do cliente, mescle manualmente (não sobrescreva arquivo existente):
```toml
[mcp_servers.windows-mcp]
command = "uvx"
args = ["windows-mcp", "serve"]
startup_timeout_sec = 60
```
  Confirme `codex mcp list` e a ferramenta visível. Consulte [README oficial Windows-MCP](https://github.com/CursorTouch/Windows-MCP#readme).
- Antigravity, **se CLI instalada e autenticada**: consulte [MCP Antigravity](https://antigravity.google/docs/mcp/), `agy mcp --help`; a configuração stdio usa command uvx, args windows-mcp, serve. Não assuma que IDE e CLI compartilham configuração.
- Mantenha transporte local stdio e controle desktop ativo; não exponha servidor HTTP sem necessidade, não desative consentimento, não aumente privilégios. Para ações gráficas, o usuário autoriza sessão de trabalho. As ferramentas de arquivo/PowerShell podem alterar estado mesmo fora de um cursor; regras continuam valendo.

## Smoke test (antes de qualquer IDE industrial)
1. No agente operador, liste ferramentas do MCP e teste ControlStatus se disponível. Registre versão e nomes de ferramentas.
2. Em sessão de laboratório vazia, abra Bloco de Notas com permissão e crie um texto fictício "FACTORY_SMOKE_001"; confirme com Snapshot/Screenshot e salve apenas em arquivo novo do laboratório.
3. Reabra/inspecione o arquivo por leitura segura, evidência com conteúdo esperado. Não capture outras janelas ou dados pessoais. Pare e libere desktop.
4. Se a ferramenta não existir, falhar ou perder foco, pare e informe. Não clique em coordenada antiga. Se for usar portal Maestri em vez de MCP, anuncie e verifique capacidades.

## Protocolo de uso
- Maestro concede uma lease lógica exclusiva a AF-OperadorWindows (janela/pasta, tarefa, duração); demais agentes podem investigar documentação sem ações GUI. Não inicie dois MCPs que movem o mesmo cursor.
- Observe janela e estado atual; escolha elemento semântico quando possível; execute ação única; observe novamente. Comandos de teclado/click só em app confirmado. Nunca aja em popup de rede, credencial, confirmação inesperada ou produção.
- Para projeto IHM/PLC: IDE vendor aprovada (ex.: TIA Portal/WinCC, CODESYS, Studio 5000, FactoryTalk, EcoStruxure ou equivalente, conforme sua licença e versão), cópia offline identificada, export/import suportado. Preferir APIs/export oficiais quando disponíveis.
- Nunca conectar a PLC/CLP real, sistema SCADA produtivo, rede industrial, drive ou máquina; não acionar Run/Stop/download/upload/force ou alterar configurações de proteção. Foco em teste isolado.
- Exporte artefato e registre screenshots do projeto offline, build/compile ou limitações, localização e hash se possível. Encerre lease após salvar cópia.

V5: prefira API/CLI do fabricante, import/export documentado, PowerShell/Python e UIA/Win32 quando mais eficientes; teste [AUTOMACAO-WINDOWS.md](AUTOMACAO-WINDOWS.md). Confira os pré-requisitos atuais (README do Windows-MCP indica Python 3.14+ e uv na versão atual; valide versão do pacote). Instalação e configuração somente quando necessárias/ aprovadas; stdio local, sem porta pública/persistência.

V8: AF-Instalador usa tooling_plan.py --profile bootstrap --include-optional, verifica pré-requisitos/versão específica revisada, agrupa autorização, executa instalação local e registra smoke em PLANO-FERRAMENTAS.md; não apenas informa comando nem marca READY sem teste.
