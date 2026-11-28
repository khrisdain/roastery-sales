"""Validate every month and build the static report site into _site/."""
import html
import json
import os
import sys
from pathlib import Path

from .data import ValidationError
from .report import load_all

ROOT = Path(__file__).resolve().parents[2]


def render(months: dict[str, dict]) -> str:
    rows = "\n".join(
        f"<tr><td>{m}</td><td>{s['bags']}</td><td>${s['revenue']:,.2f}</td>"
        f"<td>{html.escape(s['top_product'])}</td></tr>"
        for m, s in months.items())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Roastery sales</title>
<style>body{{font-family:system-ui;margin:2rem}}table{{border-collapse:collapse}}
td,th{{border:1px solid #ccc;padding:.4rem .8rem;text-align:right}}</style></head>
<body><h1>Roastery sales by month</h1>
<table><tr><th>Month</th><th>Bags</th><th>Revenue</th><th>Top product</th></tr>
{rows}
</table></body></html>
"""


def main() -> int:
    try:
        months = load_all(ROOT / "data")
    except ValidationError as exc:
        print(f"Sales data failed validation:\n{exc}", file=sys.stderr)
        return 1
    out = ROOT / "_site"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(render(months))
    (out / "data.json").write_text(json.dumps(months, indent=2, default=str) + "\n")

    lines = ["| Month | Bags | Revenue | Top product |", "|---|---|---|---|"]
    lines += [f"| {m} | {s['bags']} | ${s['revenue']:,.2f} | {s['top_product']} |" for m, s in months.items()]
    print("\n".join(lines))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("## Roastery sales\n\n" + "\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
