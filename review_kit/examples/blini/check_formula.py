"""Проверка замечания машинной рецензии о формуле (2) статьи-примера (разд. 3.2.1).

Статья: уравнение диффузии (1) dc/dt = D d²c/dx² и его решение
    (2) c(x, t) = c0/2 · (1 + erf(x / (2·sqrt(D·t)))).
Замечание машинной рецензии (machine_review_1.md): формула (2) ошибочна, решение должно
быть c0/sqrt(4πDt) · exp(−x²/(4Dt)) — при начальном условии c(x, 0) = c0·δ(x).

Проверка: подставить функции в уравнение (1) разностными производными и посмотреть, во что
они переходят при t → 0. Контроль — функция с ошибкой в аргументе erf: проверка должна
её отвергнуть, иначе она ничего не различает.

Запуск: python check_formula.py   (нужен только Python 3, без сторонних пакетов)
Код возврата: 0 — формула (2) решает уравнение (1), контроль отвергнут; 1 — иначе.
"""
from __future__ import annotations

import math
import sys

C0, D = 1.0, 0.5          # значения не важны: проверяется вид решения
H = 1e-4                  # шаг разностных производных
TOL = 1e-5                # допустимая невязка: погрешность разностной схемы ~1e-7
POINTS = [(x, t) for x in (-1.0, -0.3, 0.0, 0.4, 1.2) for t in (0.2, 0.5, 1.0, 2.0)]


def formula_2(x: float, t: float) -> float:
    """Формула (2) статьи."""
    return C0 / 2 * (1 + math.erf(x / (2 * math.sqrt(D * t))))


def gaussian(x: float, t: float) -> float:
    """Решение, которое предлагает машинная рецензия."""
    return C0 / math.sqrt(4 * math.pi * D * t) * math.exp(-x * x / (4 * D * t))


def control(x: float, t: float) -> float:
    """Контроль: в аргументе erf sqrt(2Dt) вместо 2·sqrt(Dt)."""
    return C0 / 2 * (1 + math.erf(x / math.sqrt(2 * D * t)))


def residual(f, x: float, t: float) -> float:
    """Невязка уравнения (1): dc/dt − D·d²c/dx² по центральным разностям."""
    dc_dt = (f(x, t + H) - f(x, t - H)) / (2 * H)
    d2c_dx2 = (f(x + H, t) - 2 * f(x, t) + f(x - H, t)) / H ** 2
    return dc_dt - D * d2c_dx2


def worst(f) -> float:
    return max(abs(residual(f, x, t)) for x, t in POINTS)


def main() -> int:
    print(f"Уравнение (1), D = {D:g}: наибольшая невязка в {len(POINTS)} точках".replace(".", ","))
    rows = [("формула (2) статьи", formula_2),
            ("решение из машинной рецензии", gaussian),
            ("контроль: sqrt(2Dt) в аргументе erf", control)]
    res = {}
    for name, f in rows:
        res[name] = worst(f)
        verdict = "решает (1)" if res[name] < TOL else "не решает (1)"
        print(f"  {name:<38} {res[name]:.0e}  {verdict}")

    t0 = 1e-8
    left, right = formula_2(-0.5, t0), formula_2(0.5, t0)
    print(f"Формула (2) при t = {t0:g}: c(−0,5) = {left:.3f}, c(+0,5) = {right:.3f} — ".replace(".", ",")
          + "ступенька: c0 при x > 0, 0 при x < 0.")
    print("Решение из рецензии при t → 0 собирается в точке x = 0: это начальное условие c0·δ(x).")

    ok = (res["формула (2) статьи"] < TOL and res["контроль: sqrt(2Dt) в аргументе erf"] >= TOL
          and left < 1e-9 and abs(right - C0) < 1e-9)
    if ok:
        print("Итог: формула (2) верна для ступенчатого начального условия. Статья это условие "
              "не указала, рецензия подставила другое.")
    else:
        print("Итог: проверка не прошла.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
