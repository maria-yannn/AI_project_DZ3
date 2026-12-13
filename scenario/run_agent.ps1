param (
    [string]$PromptFile,
    [string]$OutputFile,
    [string]$ApiKey,
    [string]$Folder
)

$env:NO_PROXY="127.0.0.1,localhost"
$env:no_proxy="127.0.0.1,localhost"
$env:AI4SCIENCE_DAILY_TOKEN_LIMIT="10000000"

# Берем ключи из аргументов, переданных из Linux
$env:YANDEX_CLOUD_API_KEY=$ApiKey
$env:YANDEX_CLOUD_FOLDER=$Folder

$prompt = Get-Content -Raw -Encoding UTF8 $PromptFile

Set-Location -Path "C:\Users\Пользователь\AI4Science"
& .\bin\ai4science.bat run -m deepseek $prompt | Out-File -FilePath "$env:USERPROFILE\Documents\AI_project\$OutputFile" -Encoding utf8