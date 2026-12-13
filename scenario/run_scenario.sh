#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."

MODEL="${MODEL:-deepseek}"
MAX_ROUNDS="${MAX_ROUNDS:-3}"
BUS=bus
LOG=scenario/journal.log
STATE=scenario/state
mkdir -p "$BUS"

log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" | tee -a "$LOG"; }

register() {
  local role="$1" file="$2"
  if [ -f "$file" ]; then
    local sum; sum="$(shasum -a 256 "$file" | cut -c1-16)"
    printf '%s | %s | %s | sha256 %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$role" "$file" "$sum" >> "$BUS/INDEX.md"
  else
    log "ошибка: роль «$role» не записала $file"
  fi
}

role() {
  local name="$1" round="$2" prev=$(( $2 - 1 ))
  local prompt_file="scenario/prompt_${name}_${round}.txt"
  sed -e "s/{round}/$round/g" -e "s/{prev}/$prev/g" "scenario/roles/$name.md" > "$prompt_file"
  
  log "раунд $round: $name начал"
  
  local outfile=""
  if [ "$name" = "generator" ]; then
    outfile="bus/draft_$round.md"
  else
    outfile="bus/review_$round.md"
  fi

  # Вытаскиваем ключи из .env (безопасно, они не сохраняются в скрипте)
  local key=$(grep '^YANDEX_CLOUD_API_KEY' /mnt/c/Users/Пользователь/AI4Science/.env | cut -d '=' -f2- | tr -d '"'\''\r')
  local folder=$(grep '^YANDEX_CLOUD_FOLDER' /mnt/c/Users/Пользователь/AI4Science/.env | cut -d '=' -f2- | tr -d '"'\''\r')

  # Передаем ключи в PowerShell как аргументы
  powershell.exe -ExecutionPolicy Bypass -File "C:\Users\Пользователь\Documents\AI_project\scenario\run_agent.ps1" -PromptFile "C:\Users\Пользователь\Documents\AI_project\$prompt_file" -OutputFile "$outfile" -ApiKey "$key" -Folder "$folder"
  
  log "раунд $round: $name закончил, код $?"
}

round=1; step=generator
if [ -f "$STATE" ]; then
  read -r round step < "$STATE"
  [ "$round" = done ] && { log "сценарий уже завершён: $step"; exit 0; }
  log "продолжение после остановки: раунд $round, шаг $step"
else
  log "начало сценария: модель $MODEL, раундов не больше $MAX_ROUNDS"
fi

while [ "$round" -le "$MAX_ROUNDS" ]; do
  if [ "$step" = generator ]; then
    role generator "$round"
    register генератор "$BUS/draft_$round.md"
    step=critic; echo "$round $step" > "$STATE"
  fi
  role critic "$round"
  register критик "$BUS/review_$round.md"
  if head -1 "$BUS/review_$round.md" 2>/dev/null | grep -q '^ВЕРДИКТ: принято'; then
    log "итог: черновик принят в раунде $round"
    echo "done принято в раунде $round" > "$STATE"
    exit 0
  fi
  log "раунд $round: критик отклонил черновик"
  round=$(( round + 1 )); step=generator; echo "$round $step" > "$STATE"
done
log "итог: раунды исчерпаны, черновик не принят"
echo "done не принят за $MAX_ROUNDS раундов" > "$STATE"
exit 1
