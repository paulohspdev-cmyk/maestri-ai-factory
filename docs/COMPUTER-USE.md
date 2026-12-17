# GUI Windows: Computer Use ou Windows MCP

O próprio Maestri tem Computer Use em Windows, conforme a [documentação oficial](https://www.themaestri.app/en/docs/computer-use). Ele permite interações em segundo plano em apps compatíveis; interfaces baseadas em canvas podem exigir o modo de controle direto. As CLIs podem aprender o comando `maestri computer` pela skill local. Isso não garante compatibilidade com IDE proprietária.

## Preflight
1. Confirme a versão do Maestri, Configurações → Agentes → Controle, e mantenha pedidos de permissão ativados.
2. Em workspace de teste, um único AF-OperadorWindows por vez verifica a ajuda de `maestri computer` e lista/snapshot de um app inofensivo aprovado.
3. Verifique leitura e operação inofensiva, registre resultado e finalize controle. Em alternativa avalie [Windows MCP](WINDOWS-MCP.md) já instalado em servidor local.
4. Só após smoke e aprovação, use editor nativo em projeto **offline isolado**. Se UI não for acessível, não opere às cegas. Para PLC/IHM mantenha a política [OT](SEGURANCA-OT.md).

Nenhum bypass de permissões; nenhum login, instalação, operação física ou acesso à rede industrial automático. A escolha do recurso GUI depende de teste real com o app instalado.
V5: compare com os métodos nativos e UIA descritos em [AUTOMACAO-WINDOWS.md](AUTOMACAO-WINDOWS.md). Não trocar modelo mais caro antes de tentar interface mais determinística.
