param(
  [Parameter(Mandatory = $true)][string]$DeckPath,
  [Parameter(ValueFromRemainingArguments = $true)][string[]]$Args
)

$Root = Split-Path -Parent $PSScriptRoot
$Cli = Join-Path $Root "tools\cli.mjs"
node $Cli validate $DeckPath @Args
exit $LASTEXITCODE
