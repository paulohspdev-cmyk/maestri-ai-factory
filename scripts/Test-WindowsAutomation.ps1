# Inventário local: não abre aplicativos, não instala, não controla GUI.
$ErrorActionPreference = 'Stop'
$commands = @('powershell','pwsh','python','py','uvx','claude','codex1','codex2','agy','agent','maestri','node','adb','gradle')
foreach ($name in $commands) {
    $available = $null -ne (Get-Command $name -ErrorAction SilentlyContinue | Select-Object -First 1)
    Write-Output ("{0}: {1}" -f $name, $(if ($available) { 'DETECTADO' } else { 'NAO DETECTADO' }))
}
try {
    Add-Type -AssemblyName UIAutomationClient
    $null = [System.Windows.Automation.AutomationElement]
    Write-Output 'UIA: assembly detectado; compatibilidade com editor ainda NAO VERIFICADA.'
} catch {
    Write-Output 'UIA: assembly nao detectado nesta sessao.'
}
Write-Output 'Teste por aplicativo necessario; nenhum processo, rede industrial ou arquivo de cliente aberto.'
