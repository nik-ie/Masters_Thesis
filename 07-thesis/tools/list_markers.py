"""List every \\todo{} and \\you{} marker in the thesis and the interim report, with file and line.

Rewrites the block between the markers-start/markers-end comments in 00-supervisor/review-for-cormac.md,
so the list follows the .tex files. Run from anywhere: python3 07-thesis/tools/list_markers.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILES = (["08-interim-report/interim.tex", "07-thesis/thesis.tex"]
         + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "07-thesis/frontmatter").glob("*.tex"))
         + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "07-thesis/chapters").glob("*.tex")))
REVIEW = ROOT / "00-supervisor/review-for-cormac.md"
START, END = "<!-- markers:start -->", "<!-- markers:end -->"


def markers(text):
    """Yield (kind, line, body) for each \\todo{...} / \\you{...}, braces balanced."""
    for m in re.finditer(r"\\(todo|you)\{", text):
        if text.rfind("\\newcommand", 0, m.start()) > text.rfind("\n", 0, m.start()):
            continue  # the macro definition itself
        depth, i = 1, m.end()
        while depth and i < len(text):
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = " ".join(text[m.end():i - 1].split())
        yield m.group(1), text.count("\n", 0, m.start()) + 1, body


def main():
    out, total = [], {"todo": 0, "you": 0}
    for rel in FILES:
        found = list(markers((ROOT / rel).read_text()))
        if not found:
            continue
        out.append(f"\n**`{rel}`** ({len(found)})\n")
        for kind, line, body in found:
            total[kind] += 1
            tag = "TODO" if kind == "todo" else "WRITE"
            out.append(f"- [ ] `{rel}:{line}` {tag}: {body[:220] + ('…' if len(body) > 220 else '') or '(empty)'}")
    head = f"{total['todo']} `\\todo` (decision or fact needed) and {total['you']} `\\you` (your writing) markers.\n"
    block = f"{START}\n{head}" + "\n".join(out) + f"\n{END}"
    text = REVIEW.read_text()
    REVIEW.write_text(text[:text.index(START)] + block + text[text.index(END) + len(END):])
    print(head.strip())


if __name__ == "__main__":
    main()
