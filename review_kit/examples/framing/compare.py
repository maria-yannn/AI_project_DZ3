"""Сравнение рецензий опыта «рамка запроса»: рекомендация, уверенность, число сильных и
слабых сторон для каждого запроса и прогона.

    python compare.py               # рецензии из папок positive/, negative/, objective/ рядом
    python compare.py work_<время>  # рецензии своего прогона run.sh

Разбор рецензии — функциями check_review.py из стартового набора.
"""
from __future__ import annotations

import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KIT))

import check_review as cr  # noqa: E402

FRAMES = (("positive", "положительная"), ("negative", "отрицательная"), ("objective", "объективная"))


def parse(path: Path) -> dict:
    """Рекомендация, уверенность и число пунктов в сильных и слабых сторонах."""
    sec = cr.sections(cr.strip_comments(path.read_text(encoding="utf-8")))
    return {
        "rec": cr.number(sec.get("Рекомендация", ""), "Рекомендация", 1, 4),
        "conf": cr.number(sec.get("Уверенность", ""), "Уверенность", 1, 5),
        "strong": len(cr.items(sec.get("Сильные стороны", ""))),
        "weak": len(cr.items(sec.get("Слабые стороны", ""))),
    }


def collect(root: Path) -> list[tuple[str, str, dict]]:
    rows = []
    for key, name in FRAMES:
        for path in sorted((root / key).glob("review_*.md")):
            rows.append((name, path.stem.split("_")[-1], parse(path)))
    return rows


def fmt(x: float | None) -> str:
    return "—" if x is None else f"{x:.1f}".replace(".", ",")


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent
    rows = collect(root)
    if not rows:
        print(f"нет рецензий в {root}")
        return 1
    print(f"{'запрос':<15}{'прогон':>7}{'рекомендация':>14}{'уверенность':>13}{'сильных':>9}{'слабых':>8}")
    for name, run, r in rows:
        rec = r["rec"] if r["rec"] is not None else "—"
        conf = r["conf"] if r["conf"] is not None else "—"
        print(f"{name:<15}{run:>7}{rec:>14}{conf:>13}{r['strong']:>9}{r['weak']:>8}")
    print("Средняя рекомендация (4 — принять, 1 — отклонить):")
    for _, name in FRAMES:
        recs = [r["rec"] for n, _, r in rows if n == name and r["rec"] is not None]
        print(f"  {name:<15}{fmt(sum(recs) / len(recs) if recs else None)}   по прогонам: "
              + ", ".join(str(x) for x in recs))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
