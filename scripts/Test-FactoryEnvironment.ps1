# Inventário somente leitura. Execute no Windows com autorização.
$ErrorActionPreference = 'Stop'
$names = @('git','python','py','uvx','claude','codex','codex1','codex2','agy','maestri','node','npm','java','adb','gradle','cursor','cursor-agent','agent','grok','eslint','tsc','knip','jscpd','ruff','vulture','gitleaks','semgrep','detekt')
foreach ($name in $names) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -ne $cmd) {
        Write-Output ("DISPONIVEL  {0}" -f $name)
    } else {
        Write-Output ("NAO DETECTADO  {0}" -f $name)
    }
}
Write-Output 'Presets, autenticacao, cotas, MCP, editores industriais e modo offline devem ser confirmados separadamente no Maestri.'
Write-Output 'Nenhuma instalacao, login, conexao industrial ou alteracao de sistema realizada.'
