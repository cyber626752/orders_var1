"""Метрики «до/после» для variant_1_orders.py.

Запуск из корня репозитория:  python metrics.py            («до» берётся из main)
                              python metrics.py --base main
«до»    — файл variant_1_orders.py из ветки --base (git show),
«после» — файл variant_1_orders.py в рабочей папке.
Дельта = до - после, считается скриптом. Результат пишется в metrics.md.
Нужны: git, radon, ruff (pip install -r requirements.txt).
"""
import argparse
import ast
import json
import subprocess
import sys
from datetime import datetime

MODULE = "variant_1_orders.py"
CONFIG = "ruff.toml"


def git_show(ref):
    proc = subprocess.run(
        ["git", "show", f"{ref}:{MODULE}"],
        capture_output=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        sys.exit(f"git show {ref}:{MODULE} не выполнен: {proc.stderr.strip()}")
    return proc.stdout


def max_complexity(src):
    from radon.complexity import cc_visit

    blocks = cc_visit(src)
    best = max(blocks, key=lambda b: b.complexity)
    return best.complexity, best.name


def longest_function(src):
    funcs = [
        n
        for n in ast.walk(ast.parse(src))
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    best = max(funcs, key=lambda n: n.end_lineno - n.lineno + 1)
    return best.end_lineno - best.lineno + 1, best.name


def lint_violations(src):
    proc = subprocess.run(
        [
            sys.executable, "-m", "ruff", "check",
            "--config", CONFIG,
            "--output-format", "json",
            "--stdin-filename", MODULE,
            "-",
        ],
        input=src,
        capture_output=True,
        encoding="utf-8",
    )
    try:
        return len(json.loads(proc.stdout))
    except json.JSONDecodeError:
        sys.exit(f"ruff вернул не JSON:\n{proc.stdout}\n{proc.stderr}")


def measure(src):
    cc, cc_name = max_complexity(src)
    length, len_name = longest_function(src)
    return {
        "cc": (cc, cc_name),
        "length": (length, len_name),
        "lint": (lint_violations(src), ""),
    }


def fmt(pair):
    value, name = pair
    return f"{value} ({name})" if name else str(value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="main")
    args = parser.parse_args()

    before = measure(git_show(args.base))
    with open(MODULE, encoding="utf-8") as fh:
        after = measure(fh.read())

    rows = [
        ("Максимальная цикломатическая сложность (radon cc -s)", "cc"),
        ("Длина самой длинной функции, строк", "length"),
        ("Нарушений линтера (ruff, ruff.toml)", "lint"),
    ]
    lines = [
        f"# Метрики до/после: {MODULE}",
        "",
        f"Сформировано: {datetime.now():%d.%m.%Y %H:%M}. "
        f"«До» — {args.base}:{MODULE}, «после» — рабочая копия.",
        "",
        "| Метрика | До | После | Дельта (до − после) |",
        "|---|---|---|---|",
    ]
    for title, key in rows:
        delta = before[key][0] - after[key][0]
        lines.append(
            f"| {title} | {fmt(before[key])} | {fmt(after[key])} | {delta:+d} |"
        )
    if after["lint"][0] >= before["lint"][0]:
        lines += ["", "ВНИМАНИЕ: число нарушений не уменьшилось. Проверить правки."]
    text = "\n".join(lines) + "\n"
    with open("metrics.md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
