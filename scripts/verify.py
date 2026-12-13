# SPDX-License-Identifier: MIT
"""Check bilingual source structure and compare finite calculations to their logs."""

import re
import subprocess
import sys
from collections import Counter
from difflib import unified_diff
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def displays(text):
    """Read standalone displays in these manuscripts, ignoring localized prose."""
    pattern = r"\\\[(.*?)\\\]|\\begin\{(equation|align\*?)\}(.*?)\\end\{\2\}"
    result = []
    for unnumbered, env, body in re.findall(pattern, text, re.DOTALL):
        math = re.sub(r"\\text\{[^{}]*\}", "", unnumbered + body)
        result.append((env, re.sub(r"\s+", "", math).rstrip(".。,，")))
    return result


def bilingual(folder):
    en, zh = [
        (folder / f"body-{lang}.tex").read_text(encoding="utf8")
        for lang in ("en", "zh")
    ]
    labels = re.findall(r"\\label\{([^}]+)\}", en)
    if not labels or len(labels) != len(set(labels)):
        raise ValueError(f"Missing or duplicate labels in {folder.name}")
    for pattern in (
        r"\\label\{([^}]+)\}",
        r"\\begin\{([^}]+)\}",
        r"\\(section|subsection|subsubsection)\{",
    ):
        if re.findall(pattern, en) != re.findall(pattern, zh):
            raise ValueError(
                f"{folder.name}: bilingual structure differs for {pattern}"
            )
    bib = (folder / "refs.tex").read_text(encoding="utf8")
    items = re.findall(r"\\bibitem\{([^}]+)\}", bib)
    if len(items) != len(set(items)):
        raise ValueError(f"{folder.name}: duplicate reference key")
    for pattern, allowed in [
        (r"\\(?:eq)?ref\{([^}]+)\}", labels),
        (r"\\cite(?:\[[^]]*\])?\{([^}]+)\}", items),
    ]:
        x, y = [Counter(re.findall(pattern, s)) for s in (en, zh)]
        if x != y or set(x) - set(allowed):
            raise ValueError(
                f"{folder.name}: references {x - y} / {y - x}, unknown {set(x) - set(allowed)}"
            )
    a, b = displays(en), displays(zh)
    if a != b:
        raise ValueError(
            f"{folder.name}: display differences {Counter(a) - Counter(b)} / {Counter(b) - Counter(a)}"
        )
    print(
        f"{folder.name}   {len(labels)} labels, {len(a)} displays, {len(items)} references",
        flush=True,
    )


def calculation(name):
    directory = ROOT / "checks"
    process = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(directory / f"verify_{name}.py")],
        check=True,
        stdout=subprocess.PIPE,
        encoding="utf8",
    )
    expected = (directory / "expected" / f"{name}.txt").read_text(encoding="utf8")
    actual = process.stdout
    if expected.splitlines() != actual.splitlines():
        diff = unified_diff(
            expected.splitlines(),
            actual.splitlines(),
            "expected",
            "actual",
            lineterm="",
        )
        raise ValueError("\n".join(diff))
    print(f"{name}   output matches checks/expected/{name}.txt", flush=True)


if __name__ == "__main__":
    for slug in ("01-powers", "02-fourier", "03-variance"):
        bilingual(ROOT / slug)
    for name in ("cubes", "fourier", "variance"):
        calculation(name)
