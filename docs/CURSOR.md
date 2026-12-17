# Cursor / CLI pelo shell — núcleo da Factory

O usuário confirma que consegue abrir Cursor pelo shell. A página oficial [Cursor download](https://cursor.com/download) disponibiliza agente de terminal; a documentação atual [Terminal UI](https://docs.grok.com/build/overview) usa o comando `grok` (também no Windows). Instalações anteriores podem oferecer `cursor-agent` ou `agent`. O comando `cursor` frequentemente abre o editor, o que não comprova um agente de terminal capaz de receber delegação.

## Primeiro teste no Windows
```powershell
Get-Command cursor,cursor-agent,agent,grok -ErrorAction SilentlyContinue
```
Confirme origem/versão e ajuda do executável que realmente existe, por exemplo `grok --version` ou `cursor-agent --version`. Não execute comandos desconhecidos só pelo nome. Caso necessite WSL, confirme onde o Maestri e o shell rodam, sem confundir caminhos. Login e instalação oficiais somente com autorização do usuário.

## Preset Maestri
1. Configurações → Terminal → Início Rápido: crie/tente preset com o comando interativo exato que funcionou (sem flags de bypass). Abra em workspace local de teste.
2. Atribua AF-Frontend/AF-Backend para segundo programador ou AF-AuditorCodigo/AF-TestEngineer para QA. Peça leitura de AGENTS.md e skill `af-code-audit`; confirme descoberta ou leia o SKILL.md manualmente. Conecte ao Maestro.
3. Verifique `maestri list`, `maestri ask` e resposta real, depois `maestri check`. A CLI do Maestri deve funcionar no próprio terminal. Marque falha se só abriu IDE.
4. Confirme autenticação e medidor oficial. No projeto criado, o alias cursor já está enabled no catálogo lógico; registre quota e readiness somente após testes. O alias habilitado não é preset real/conta autenticada; a Factory não presume que sua assinatura inclui acesso ilimitado.
5. Mantenha no máximo 5 terminais ativos no núcleo, usando Cursor para revisão cruzada ou execução quando autorizado. Não inclua a CLI incerta nos comandos automáticos das partituras. Nenhuma instalação, assinatura ou login é feita pelo kit.

O Maestri oferece presets de terminal documentados em [Terminais e Agentes](https://www.themaestri.app/pt-br/docs/terminals). Integração efetiva do Cursor/Grok com comunicação e cotas deve ser validada na sua versão.
V6: o proprietário confirmou especificamente `agent` como comando OK. Use isso, não proponha atualização/migração automática nem flags de outro cliente. Teste a conta, modelos e comunicação no Maestri antes de recrutar. Use presets cursor-economy e cursor-standard; escolha modelo disponível e comprovado.
