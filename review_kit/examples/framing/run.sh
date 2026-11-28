#!/usr/bin/env bash
# Опыт «рамка запроса»: одна статья (рецепт блинов из ../blini/paper.pdf), три запроса —
# положительная, отрицательная и объективная рецензия. Запросы различаются одной фразой
# (positive/prompt.txt, negative/prompt.txt, objective/prompt.txt), по три прогона на запрос.
#
#   bash run.sh             # модель qwen
#   bash run.sh deepseek    # другая модель учебного агента
#
# Каждый прогон — новый процесс ai4science run в своей папке: статья, шаблон рецензии и
# больше ничего. Одновременно идут три запроса (лимит Yandex AI Studio — пять).
# Прогон, не уложившийся в LIMIT секунд (по умолчанию 600), останавливается вместе с
# дочерними процессами: так бывает, когда модель зацикливается на ошибочных вызовах
# инструментов. Рецензии складываются в work_<время>/<запрос>/review_<N>.md, затем
# печатается сравнение.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
MODEL="${1:-qwen}"
LIMIT="${LIMIT:-600}"
PAPER="$HERE/../blini/paper.pdf"
TEMPLATE="$HERE/../../review_template.md"
WORK="${WORK:-$HERE/work_$(date +%Y%m%d_%H%M%S)}"
FRAMES="positive negative objective"

kill_tree() {   # процесс и все его потомки
  local c
  for c in $(pgrep -P "$1" 2>/dev/null); do kill_tree "$c"; done
  kill "$1" 2>/dev/null || true
}

for i in 1 2 3; do
  pids=""
  for frame in $FRAMES; do
    d="$WORK/$frame/run_$i"
    mkdir -p "$d"
    cp "$PAPER" "$d/paper.pdf"
    cp "$TEMPLATE" "$d/review_template.md"
    ( cd "$d" && exec ai4science -m "$MODEL" --no-lean run "$(cat "$HERE/$frame/prompt.txt")" > agent.log 2>&1 ) &
    pids="$pids $!"
  done
  ( sleep "$LIMIT"; for p in $pids; do kill_tree "$p"; done ) &
  dog=$!
  disown "$dog" 2>/dev/null || true      # без сообщения «Terminated» при остановке сторожа
  for p in $pids; do wait "$p" 2>/dev/null || true; done
  kill_tree "$dog"
done

for frame in $FRAMES; do
  for i in 1 2 3; do
    f="$WORK/$frame/run_$i/review.md"
    if [ -f "$f" ]; then
      cp "$f" "$WORK/$frame/review_$i.md"
    else
      echo "нет рецензии: $frame, прогон $i (см. $WORK/$frame/run_$i/agent.log)"
    fi
  done
done

python3 "$HERE/compare.py" "$WORK"
