"""Проверка файла рецензии по форме конференции курса AI4Science-YSDA 2026.

Запуск:
    python check_review.py my_review.md

Обязательные проверки (код возврата 1, если хоть одна не прошла):
  1. есть все разделы формы;
  2. рекомендация — число от 1 до 4, уверенность — от 1 до 5;
  3. в слабых сторонах не меньше двух пунктов, и у каждого есть ссылка на место в статье;
  4. в сравнении с машинной рецензией заполнены «Добавила», «Упустила», «Ошиблась».
Предупреждения (код возврата не меняют): длина изложения и всей рецензии, общие слова без
места в статье, оценки авторов вместо работы, рекомендация без опоры на слабые стороны.

Скрипт проверяет форму рецензии. Верна ли рецензия по существу, решает рецензент.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

SECTIONS = ("Краткое изложение", "Сильные стороны", "Слабые стороны", "Вопросы авторам",
            "Рекомендация", "Уверенность", "Сравнение с машинной рецензией")

# Ссылка на место в статье: раздел, рисунок, таблица, формула, приложение, страница, абзац.
LOCATION = re.compile(
    r"(разд|подразд|§|рис\.|рисун|табл|формул|уравнен|прилож|лемм|теорем|алгоритм|"
    r"с\.\s*\d|стр\.|страниц|абзац|строк|section|sec\.|fig|table|eq\.|appendix|"
    r"\(\d+\)|\b\d+\.\d+\b)", re.IGNORECASE)
VAGUE = re.compile(r"(нужно улучшить|слабые эксперименты|эксперименты слабые|неубедительн|"
                   r"новизна ограничена|новизна невелика|плохо написан)", re.IGNORECASE)
PERSONAL = re.compile(r"(авторы[,\s]+(?:(?:явно|по-видимому|видимо)[,\s]+)?"
                      r"(?:не понимают|плохо знаком|не разбираются|не знают)|"
                      r"некомпетентн|непрофессиональн\w* авторы)", re.IGNORECASE)
# Сокращения с точкой, которые не заканчивают предложение: «разд. 3.1», «табл. 2», «с. 4».
ABBR = re.compile(r"\b(?:подразд|разд|табл|рис|стр|ур|прил|гл|см|ср|др|т\.\s?е|т\.\s?к|т\.\s?п|"
                  r"и\s?т\.\s?д|с(?=\.\s*\d))\.", re.IGNORECASE)


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    passed: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def sections(text: str) -> dict[str, str]:
    """Тексты разделов второго уровня: заголовок -> содержимое до следующего заголовка."""
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def items(block: str) -> list[str]:
    """Пункты списка вместе со строками продолжения."""
    found: list[str] = []
    for line in block.splitlines():
        m = re.match(r"^\s*(?:[-*•]|\d+[.)])\s*(.*)$", line)
        if m and re.match(r"^\s*(?:[-*•]|\d+[.)])(?:\s|$)", line):
            if m.group(1).strip():          # пустой пункт шаблона не считается
                found.append(line.strip())
        elif found and line.strip() and not line.lstrip().startswith("<!--"):
            found[-1] += " " + line.strip()
    return found


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def number(block: str, label: str, lo: int, hi: int) -> int | None:
    values = [int(x) for x in re.findall(rf"{label}\s*[:：]\s*(\d+)", block, flags=re.I)]
    values = [v for v in values if lo <= v <= hi]
    return values[-1] if values else None


def check(text: str) -> Report:
    rep = Report()
    text = strip_comments(text)
    sec = sections(text)
    missing = [s for s in SECTIONS if s not in sec]
    if missing:
        rep.errors.append("нет разделов: " + ", ".join(missing))
    else:
        rep.passed.append("все разделы формы на месте")

    rec = number(sec.get("Рекомендация", ""), "Рекомендация", 1, 4)
    conf = number(sec.get("Уверенность", ""), "Уверенность", 1, 5)
    if rec is None:
        rep.errors.append("рекомендация не указана числом от 1 до 4 (строка «Рекомендация: N»)")
    if conf is None:
        rep.errors.append("уверенность не указана числом от 1 до 5 (строка «Уверенность: N»)")
    if rec is not None and conf is not None:
        rep.passed.append(f"рекомендация {rec}, уверенность {conf}")

    weak = items(sec.get("Слабые стороны", ""))
    no_place = [w for w in weak if not LOCATION.search(w)]
    if len(weak) < 2:
        rep.errors.append(f"слабых сторон {len(weak)}: нужно не меньше двух")
    elif no_place:
        rep.errors.append("слабые стороны без места в статье: "
                          + "; ".join(w[:70] for w in no_place))
    else:
        rep.passed.append(f"слабых сторон {len(weak)}, у каждой указано место в статье")

    comp = sec.get("Сравнение с машинной рецензией", "")
    def filled(key: str) -> bool:
        m = re.search(rf"{key}[ \t]*[:：][ \t]*([^\n]*)", comp, flags=re.I)
        return bool(m) and len(m.group(1).strip()) >= 10

    gaps = [key for key in ("Добавила", "Упустила", "Ошиблась") if not filled(key)]
    if gaps:
        rep.errors.append("в сравнении с машинной рецензией не заполнено: " + ", ".join(gaps))
    else:
        rep.passed.append("сравнение с машинной рецензией заполнено")

    summary = ABBR.sub("", sec.get("Краткое изложение", ""))
    n_sent = len(re.findall(r"[.!?](?:\s|$)", summary.strip()))
    if not 3 <= n_sent <= 6:
        rep.warnings.append(f"в кратком изложении {n_sent} предложений, ожидается 3–5")
    words = len(text.split())
    if words > 1200:
        rep.warnings.append(f"рецензия длиной {words} слов: проверьте повторы между разделами")
    for w in weak:
        if VAGUE.search(w) and not LOCATION.search(w):
            rep.warnings.append("общие слова без места в статье: " + w[:70])
    if PERSONAL.search(text):
        rep.warnings.append("оценка авторов вместо работы: переформулируйте как замечание к тексту")
    if rec is not None and rec <= 2 and len(weak) < 3:
        rep.warnings.append("рекомендация 1–2 при малом числе слабых сторон: объясните, какие из них решающие")
    return rep


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    rep = check(path.read_text(encoding="utf-8"))
    for line in rep.passed:
        print(f"  ✓ {line}")
    for line in rep.errors:
        print(f"  ✗ {line}")
    for line in rep.warnings:
        print(f"  ! {line}")
    print("Итог:", "форма рецензии в порядке" if rep.ok else "есть ошибки формы")
    return 0 if rep.ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
