# Windows PowerShell 7.4+ with System.Drawing. Run from any directory.
param([int]$Samples=3)
$ErrorActionPreference='Stop'
$references = @([System.Drawing.Bitmap].Assembly.Location,
    [System.Drawing.Color].Assembly.Location,'System.Runtime',
    'System.Threading.Tasks.Parallel','System.Runtime.InteropServices',
    'System.Numerics.Vectors','System.Console','System.Collections',
    'System.Linq','System.Threading','System.IO','System.Memory') +
    @(Get-ChildItem $PSHOME -Filter 'System.Private.Windows*.dll' |
        ForEach-Object { $_.FullName })
Add-Type -ReferencedAssemblies $references -TypeDefinition (Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'Pentacubes.cs')) -CompilerOptions '/optimize'
$csv=Join-Path $PSScriptRoot '../solids/pentacubes/symmetry-coordinates.csv'
[Pentacubes]::Draw($csv,(Join-Path $PSScriptRoot 'cover.png'),$false,640,$Samples)
[Pentacubes]::Draw($csv,(Join-Path $PSScriptRoot 'cf6.png'),$true,1024,$Samples)
