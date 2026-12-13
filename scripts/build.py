# SPDX-License-Identifier: MIT
"""Build the manuscripts with XeLaTeX and embed any missing Fandol text maps."""

import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fontTools.ttLib import TTFont
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ("01-powers", "02-fourier", "03-variance")
LANGUAGES = ("en", "zh")


def font_map(name):
    """Return an Adobe-Identity map built from the installed Fandol OTF."""
    path = subprocess.check_output(["kpsewhich", name + ".otf"], text=True).strip()
    font = TTFont(path)
    try:
        mapping = {}
        for codepoint, glyph in font.getBestCmap().items():
            if glyph.startswith("cid") and codepoint <= 0xFFFF:
                mapping[int(glyph[3:])] = codepoint
    finally:
        font.close()
    if not mapping:
        raise RuntimeError(f"No CID map available for {name}")
    lines = [
        "/CIDInit /ProcSet findresource begin",
        "12 dict begin",
        "begincmap",
        "/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def",
        "/CMapName /FandolUnicode def",
        "/CMapType 2 def",
        "1 begincodespacerange",
        "<0000> <FFFF>",
        "endcodespacerange",
    ]
    pairs = [f"<{cid:04X}> <{cp:04X}>" for cid, cp in sorted(mapping.items())]
    for i in range(0, len(pairs), 96):
        block = pairs[i : i + 96]
        lines.extend([f"{len(block)} beginbfchar", *block, "endbfchar"])
    lines.extend(
        ["endcmap", "CMapName currentdict /CMap defineresource pop", "end", "end"]
    )
    stream = DecodedStreamObject()
    stream.set_data(("\n".join(lines) + "\n").encode("ascii"))
    return stream.flate_encode()


def finish(raw, dest, language):
    # Clone the complete document including PDF bookmarks and link destinations.
    writer = PdfWriter(clone_from=str(raw))
    seen = {}
    for page in writer.pages:
        for ref in page["/Resources"]["/Font"].values():
            font = ref.get_object()
            name = str(font.get("/BaseFont", ""))
            if "Fandol" not in name or "/ToUnicode" in font:
                continue
            name = name.split("+")[-1].split("-Identity-")[0].lstrip("/")
            if name not in seen:
                seen[name] = writer._add_object(font_map(name))
            font[NameObject("/ToUnicode")] = seen[name]
    # Keep only public descriptive metadata. The byline is optional.
    info = writer.metadata or {}
    writer.metadata = {
        key: str(info[key])
        for key in ("/Title", "/Subject", "/Author")
        if info.get(key)
    }
    final = raw.with_name("finished.pdf")
    writer.write(str(final))
    doc = PdfReader(final)
    if not doc.outline or not doc.metadata.title:
        raise ValueError(f"{raw} is missing bookmarks or a title")
    if language == "zh" and "摘要" not in doc.pages[0].extract_text().replace(" ", ""):
        raise ValueError(f"Missing Chinese text map in {raw}")
    if not dest.exists() or final.read_bytes() != dest.read_bytes():
        dest.write_bytes(final.read_bytes())
    return f"{dest.relative_to(ROOT)} ({len(doc.pages)} pages)"


def compile_one(task):
    folder, lang = task
    here = ROOT / folder
    tmp = ROOT / ".build" / folder / lang
    tmp.mkdir(exist_ok=True, parents=True)
    rel = Path(os.path.relpath(tmp, here)).as_posix()
    cmd = [
        "xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-no-shell-escape",
        "-file-line-error",
        "-output-directory=" + rel,
        lang + ".tex",
    ]
    env = os.environ.copy()
    env.setdefault("SOURCE_DATE_EPOCH", "1797120000")
    env.setdefault("FORCE_SOURCE_DATE", "1")
    for pass_number in (1, 2, 3):
        proc = subprocess.run(
            cmd,
            cwd=here,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        (tmp / f"pass-{pass_number}.txt").write_bytes(proc.stdout)
        if proc.returncode:
            raise RuntimeError(
                f"{here.name}/{lang}\n" + proc.stdout.decode("utf8", "replace")[-2000:]
            )
        log = (tmp / f"{lang}.log").read_text(encoding="utf8", errors="replace")
        if pass_number >= 2 and not re.search(
            r"Rerun to get|Label\(s\) may have changed", log
        ):
            break
    errors = re.findall(
        r"^.*(?:undefined references|undefined citations|multiply defined|Missing character:|^! |Rerun to get cross-references).*",
        log,
        re.MULTILINE,
    )
    if errors:
        raise RuntimeError("\n".join([str(tmp), *errors]))
    warnings = re.findall(r"^Overfull .*", log, re.MULTILINE)
    if warnings:
        print(folder, lang, *warnings, sep="\n", file=sys.stderr)
    dest = here / (folder[3:] + "-" + lang + ".pdf")
    return finish(tmp / f"{lang}.pdf", dest, lang)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", choices=PAPERS, help="Build one paper only")
    parser.add_argument("--lang", choices=LANGUAGES, help="Build one language only")
    parser.add_argument("--jobs", type=int, default=2, help="Simultaneous XeLaTeX runs")
    args = parser.parse_args()
    subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / "rules.py")], check=True
    )
    targets = [
        (p, l)
        for p in PAPERS
        for l in LANGUAGES
        if (not args.paper or p == args.paper) and (not args.lang or l == args.lang)
    ]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for line in pool.map(compile_one, targets):
            print(line, flush=True)


if __name__ == "__main__":
    main()
