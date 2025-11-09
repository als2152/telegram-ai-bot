$requiredFiles = @('Dockerfile', 'bot.py', 'config.py', 'requirements.txt', '.env')
$requiredFolders = @('handlers', 'services')

Write-Host "🔍 Проверка структуры проекта:" -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan

Write-Host "📄 Проверка файлов:" -ForegroundColor Yellow
foreach ($file in $requiredFiles) {
    $exists = Test-Path $file
    $status = if ($exists) { "✅" } else { "❌" }
    Write-Host "  $status $file" -ForegroundColor (if ($exists) { "Green" } else { "Red" })
}

Write-Host "
📁 Проверка папок:" -ForegroundColor Yellow
foreach ($folder in $requiredFolders) {
    $exists = Test-Path $folder -PathType Container
    $status = if ($exists) { "✅" } else { "❌" }
    Write-Host "  $status $folder/" -ForegroundColor (if ($exists) { "Green" } else { "Red" })
}

Write-Host "
📍 Текущая папка: $PWD" -ForegroundColor Cyan
Write-Host "📋 Содержимое папки:" -ForegroundColor Yellow
Get-ChildItem | ForEach-Object {
    $type = if ($_.PSIsContainer) { "📁" } else { "📄" }
    Write-Host "  $type $($_.Name)" -ForegroundColor White
}
