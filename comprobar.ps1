# comprobar.ps1 - revisa lo preparado con git add ANTES de hacer git commit
# Uso (raiz del repo, con .venv activado):  .\comprobar.ps1
# Si sale algun FALLO en rojo, no hagas commit hasta corregirlo.

Set-Location $PSScriptRoot
$script:fallos = 0
function Fallo($m) { Write-Host "  FALLO: $m" -ForegroundColor Red; $script:fallos++ }
function Ok($m)    { Write-Host "  OK: $m" -ForegroundColor Green }

Write-Host "1. README es el de este proyecto"
$primera = Get-Content README.md -TotalCount 1 -Encoding UTF8
if ($primera -like "# Plataforma de vigilancia*") { Ok $primera }
else { Fallo "la primera linea del README es: $primera" }

Write-Host "2. Ficheros preparados para el commit"
$prep = @(git diff --cached --name-only)
if ($prep.Count -eq 0) { Fallo "no hay nada preparado (falta git add)" }
foreach ($f in $prep) {
    Write-Host "     $f"
    if ($f -match '^data/|(^|/)\.env$|\.(parquet|csv|zip|tar|gz)$') {
        Fallo "$f no debe subirse (datos o secretos)"
    } elseif ((Test-Path $f) -and (Get-Item $f).Length -gt 1MB) {
        Fallo "$f pesa mas de 1 MB"
    }
}

Write-Host "3. Lineas nuevas sin contenido de otros proyectos ni del trabajo"
$nuevas = git diff --cached -U0 -- . ":(exclude)comprobar.ps1" |
    Where-Object { $_ -match '^\+' -and $_ -notmatch '^\+\+\+' }
$malas = @($nuevas | Where-Object { $_ -match 'tenis|tennis|ineco|adif' })
if ($malas.Count) { Fallo "aparecen palabras prohibidas:"; $malas | Select-Object -First 5 | ForEach-Object { Write-Host "     $_" } }
else { Ok "nada sospechoso en $(@($nuevas).Count) lineas nuevas" }

Write-Host "4. Tests"
python -m pytest -q
if ($LASTEXITCODE -eq 0) { Ok "tests pasados" } else { Fallo "fallan tests" }

Write-Host "5. Resumen de cambios (revisalo: un fichero con muchas lineas borradas es sospechoso)"
git diff --cached --stat

if ($script:fallos) { Write-Host "`n$($script:fallos) FALLO(S): NO hagas commit." -ForegroundColor Red; exit 1 }
Write-Host "`nTodo correcto: puedes hacer git commit." -ForegroundColor Green
