"""Тесты проверки формы рецензии: python -m pytest -q (из папки review_kit)."""
from __future__ import annotations

import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

import check_review as cr  # noqa: E402

GOOD = (KIT / "examples" / "good_review.md").read_text(encoding="utf-8")
WEAK = (KIT / "examples" / "weak_review.md").read_text(encoding="utf-8")
BLINI = (KIT / "examples" / "blini" / "review.md").read_text(encoding="utf-8")
TEMPLATE = (KIT / "review_template.md").read_text(encoding="utf-8")


def test_blini_example_passes_without_warnings():
    rep = cr.check(BLINI)
    assert rep.ok, rep.errors
    assert not rep.warnings, rep.warnings
    assert any("рекомендация 1" in p for p in rep.passed)


def test_abbreviations_do_not_end_sentences():
    head, tail = GOOD.split("## Краткое изложение", 1)
    rest = tail.split("## Сильные стороны", 1)[1]
    summary = "Метод описан в разд. 3.1 и табл. 2. Проверка — в разд. 4. Вывод — в разд. 5, с. 7."
    rep = cr.check(head + "## Краткое изложение\n\n" + summary + "\n\n## Сильные стороны" + rest)
    assert not any("в кратком изложении" in w for w in rep.warnings), rep.warnings


def test_good_review_passes():
    rep = cr.check(GOOD)
    assert rep.ok, rep.errors
    assert any("рекомендация 2" in p for p in rep.passed)


def test_weak_review_fails_on_places_and_comparison():
    rep = cr.check(WEAK)
    assert not rep.ok
    text = " ".join(rep.errors)
    assert "без места в статье" in text
    assert "Добавила" in text and "Упустила" in text and "Ошиблась" in text


def test_weak_review_warns_about_tone():
    rep = cr.check(WEAK)
    assert any("оценка авторов" in w for w in rep.warnings)


def test_template_is_not_a_review():
    rep = cr.check(TEMPLATE)
    assert not rep.ok
    errors = " ".join(rep.errors)
    assert "рекомендация не указана" in errors
    assert "слабых сторон 0" in errors                       # пустой пункт не считается
    assert "Добавила, Упустила, Ошиблась" in errors          # пустые поля сравнения


def test_comparison_field_does_not_borrow_next_line():
    text = GOOD.replace("- Добавила: искажённую запись в списке литературы — у одной ссылки испорчен список авторов.",
                        "- Добавила:")
    rep = cr.check(text)
    assert any("не заполнено: Добавила" in e for e in rep.errors)


def test_recommendation_out_of_range():
    rep = cr.check(GOOD.replace("Рекомендация: 2", "Рекомендация: 7"))
    assert any("рекомендация не указана" in e for e in rep.errors)


def test_missing_section():
    rep = cr.check(GOOD.replace("## Вопросы авторам", "## Вопросы"))
    assert any("Вопросы авторам" in e for e in rep.errors)


def test_single_weakness_is_not_enough():
    head, tail = GOOD.split("## Слабые стороны", 1)
    rest = tail.split("## Вопросы авторам", 1)[1]
    one = head + "## Слабые стороны\n\n- В разд. 4.2 нет разброса по повторам.\n\n## Вопросы авторам" + rest
    rep = cr.check(one)
    assert any("слабых сторон 1" in e for e in rep.errors)


def test_comments_are_ignored():
    rep = cr.check(GOOD.replace("Рекомендация: 2", "Рекомендация: 2\n<!-- Рекомендация: 9 -->"))
    assert rep.ok


def test_main_exit_codes(tmp_path):
    good = tmp_path / "good.md"
    good.write_text(GOOD, encoding="utf-8")
    weak = tmp_path / "weak.md"
    weak.write_text(WEAK, encoding="utf-8")
    assert cr.main(["check_review.py", str(good)]) == 0
    assert cr.main(["check_review.py", str(weak)]) == 1
