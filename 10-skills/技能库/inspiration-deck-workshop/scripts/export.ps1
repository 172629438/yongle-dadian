param(
  [Parameter(Mandatory = $true)][string]$DeckPath,
  [ValidateSet("png", "pdf")][string]$Format = "png",
  [string]$Out = ""
)

$Root = Split-Path -Parent $PSScriptRoot
$Cli = Join-Path $Root "tools\cli.mjs"

if ($Out -eq "") {
  node $Cli export $DeckPath --format $Format
} else {
  node $Cli export $DeckPath --format $Format --out $Out
}
exit $LASTEXITCODE
