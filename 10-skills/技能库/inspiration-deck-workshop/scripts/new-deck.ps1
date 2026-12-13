param(
  [Parameter(Mandatory = $true)][string]$Name,
  [string]$Template = "starter",
  [string]$Theme = "clear-board"
)

$Root = Split-Path -Parent $PSScriptRoot
$Cli = Join-Path $Root "tools\cli.mjs"
node $Cli new $Name --template $Template --theme $Theme
exit $LASTEXITCODE
