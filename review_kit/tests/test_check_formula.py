"""Тесты проверки формулы (2) из разобранного примера: python -m pytest -q (из папки review_kit)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "blini" / "check_formula.py"
spec = importlib.util.spec_from_file_location("check_formula", SCRIPT)
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)


def test_formula_2_solves_the_equation():
    assert cf.worst(cf.formula_2) < cf.TOL


def test_gaussian_from_the_review_also_solves_it():
    assert cf.worst(cf.gaussian) < cf.TOL


def test_control_is_rejected():
    assert cf.worst(cf.control) >= cf.TOL


def test_initial_condition_is_a_step():
    assert cf.formula_2(-0.5, 1e-8) < 1e-9
    assert abs(cf.formula_2(0.5, 1e-8) - cf.C0) < 1e-9


def test_main_exit_code():
    assert cf.main() == 0
