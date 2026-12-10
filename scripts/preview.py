"""Builds _preview/index.html: README.md wrapped in GitHub-like profile styling.

Only handles the markdown this README uses (HTML blocks, paragraphs, bold,
italic, links, one table). Serve the repo root and open /_preview/.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def inline(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![*\w])\*(.+?)\*(?!\*)", r"<em>\1</em>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)


def convert(md):
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        b = block.strip()
        if b.startswith("|"):
            rows = [r.strip().strip("|").split("|") for r in b.splitlines()]
            body = "".join("<tr>" + "".join(f"<td>{inline(c.strip())}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f"<table><tbody>{body}</tbody></table>")
        elif b.startswith("<"):
            out.append(b)
        else:
            out.append(f"<p>{inline(b)}</p>")
    return "\n".join(out).replace('srcset="assets/', 'srcset="../assets/').replace('src="assets/', 'src="../assets/')


CSS = """
:root{color-scheme:light dark}
body{margin:0;background:#fff;color:#1f2328;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
@media (prefers-color-scheme:dark){body{background:#0d1117;color:#e6edf3}.box{border-color:#30363d!important}td{border-color:#30363d!important}a{color:#4493f8}tr:nth-child(2n){background:#151b23!important}}
a{color:#0969da;text-decoration:none}
.wrap{max-width:900px;margin:32px auto;padding:0 16px}
.box{border:1px solid #d1d9e0;border-radius:6px;padding:24px}
.label{font:12px ui-monospace,monospace;opacity:.7;margin:0 0 16px}
img{max-width:100%;vertical-align:middle}
table{border-collapse:collapse;display:block;width:max-content;max-width:100%;overflow:auto;margin:0 0 16px}
td{border:1px solid #d1d9e0;padding:6px 13px}
tr:nth-child(2n){background:#f6f8fa}
p{margin:0 0 16px}
"""


def main():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
        html = convert(f.read())
    os.makedirs(os.path.join(ROOT, "_preview"), exist_ok=True)
    with open(os.path.join(ROOT, "_preview", "index.html"), "w", encoding="utf-8") as f:
        f.write(f'<!doctype html><meta charset="utf-8"><title>devantaris / README.md</title><style>{CSS}</style>'
                f'<div class="wrap"><div class="box"><p class="label">devantaris / README.md</p>{html}</div></div>')
    print("wrote _preview/index.html")


if __name__ == "__main__":
    main()
