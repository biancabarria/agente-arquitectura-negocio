<#
.SYNOPSIS
  Crea una iniciativa nueva copiando iniciativas/_plantilla.
.EXAMPLE
  ./scripts/nueva-iniciativa.ps1 -Id INI-0001 -Nombre "Divisa no euro"
#>
param(
    [Parameter(Mandatory = $true)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]*$')][string]$Id,
    [Parameter(Mandatory = $true)][string]$Nombre
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$plantilla = Join-Path $raiz 'iniciativas/_plantilla'

# Nombre corto: minúsculas, sin acentos, con guiones
$corto = $Nombre.ToLowerInvariant().Normalize([Text.NormalizationForm]::FormD)
$corto = -join ($corto.ToCharArray() | Where-Object { [Globalization.CharUnicodeInfo]::GetUnicodeCategory($_) -ne 'NonSpacingMark' })
$corto = ($corto -replace '[^a-z0-9]+', '-').Trim('-')

$destino = Join-Path $raiz "iniciativas/$Id-$corto"
if (Test-Path $destino) { throw "Ya existe: $destino" }

Copy-Item -Path $plantilla -Destination $destino -Recurse
Get-ChildItem -Path $destino -Recurse -File -Filter *.md | ForEach-Object {
    $texto = [IO.File]::ReadAllText($_.FullName, [Text.Encoding]::UTF8)
    $texto = $texto.Replace('[ID iniciativa]', $Id).Replace('[ID] [Nombre]', "$Id $Nombre").Replace('INI-NNNN', $Id)
    [IO.File]::WriteAllText($_.FullName, $texto, (New-Object Text.UTF8Encoding $false))
}

Write-Host "Iniciativa creada en $destino"
Write-Host "Siguiente paso: carga los documentos en 01-entradas/ y ejecuta /analizar-documentacion"
