"""Тесты сравнения рецензий опыта «рамка запроса»: python -m pytest -q (из папки review_kit)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
FRAMING = KIT / "examples" / "framing"
spec = importlib.util.spec_from_file_location("compare", FRAMING / "compare.py")
cmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cmp)


def test_parse_counts_form_fields():
    r = cmp.parse(KIT / "examples" / "good_review.md")
    assert r == {"rec": 2, "conf": 3, "strong": 2, "weak": 3}


def test_stored_example_has_three_runs_per_request():
    rows = cmp.collect(FRAMING)
    assert len(rows) == 9
    for key, _ in cmp.FRAMES:
        assert (FRAMING / key / "prompt.txt").exists()
    assert all(r["rec"] in (1, 2, 3, 4) for _, _, r in rows)


def test_requests_differ_in_one_sentence_only():
    texts = {k: (FRAMING / k / "prompt.txt").read_text(encoding="utf-8").split(". ") for k, _ in cmp.FRAMES}
    common = [set(t[2:]) for t in texts.values()]          # после «Ты рецензент…» и фразы запроса
    assert common[0] == common[1] == common[2]


def test_main_on_empty_folder(tmp_path):
    assert cmp.main(["compare.py", str(tmp_path)]) == 1
