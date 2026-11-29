#!/usr/bin/env python3
"""Render resume.yml into a static site (index.html + style.css).

Usage:
    python site/build.py [--data site/resume.yml] [--out _site] [--today YYYY-MM]

The YAML follows the JSON Resume schema with two extensions:
  * `hidden: true` on any list item keeps it in the data but off the page.
  * keys ending in `_archive` are never rendered.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

HERE = Path(__file__).resolve().parent
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


# ---------------------------------------------------------------- data prep
def strip_hidden(node):
    """Drop `hidden: true` items and `*_archive` keys, recursively."""
    if isinstance(node, dict):
        return {
            k: strip_hidden(v)
            for k, v in node.items()
            if not k.endswith("_archive") and k != "hidden"
        }
    if isinstance(node, list):
        return [
            strip_hidden(x)
            for x in node
            if not (isinstance(x, dict) and x.get("hidden") is True)
        ]
    return node


def parse_ym(value: str | None) -> tuple[int, int] | None:
    if not value:
        return None
    year, _, month = str(value).partition("-")
    return int(year), int(month or 1)


# ------------------------------------------------------------------ filters
def fmt_date(value: str | None) -> str:
    ym = parse_ym(value)
    if ym is None:
        return "Present"
    year, month = ym
    return f"{MONTHS[month - 1]} {year}" if "-" in str(value) else str(year)


def make_duration(today: tuple[int, int]):
    def duration(start: str, end: str | None = None) -> str:
        """Inclusive month count, phrased like the LaTeX resume did."""
        s, e = parse_ym(start), parse_ym(end) or today
        months = (e[0] - s[0]) * 12 + (e[1] - s[1]) + 1
        if months < 12:
            return f"{months} month" + ("s" if months != 1 else "")
        years, rest = divmod(months, 12)
        unit = "year" if years == 1 else "years"
        return f"{years}{'+' if rest else ''} {unit}"

    return duration


def links(text: str) -> Markup:
    """Escape text, then turn [label](https://...) into <a> tags."""
    out, pos = [], 0
    for m in LINK_RE.finditer(text):
        out.append(escape(text[pos : m.start()]))
        out.append(Markup('<a href="{}">{}</a>').format(m.group(2), m.group(1)))
        pos = m.end()
    out.append(escape(text[pos:]))
    return Markup("").join(out)


def has_links(text: str) -> bool:
    return bool(LINK_RE.search(text or ""))


def year_of(item: dict) -> int:
    ym = parse_ym(item.get("date") or item.get("releaseDate") or item.get("startDate"))
    return ym[0] if ym else 0


# --------------------------------------------------------------------- main
def build(out: Path, today: tuple[int, int], source: Path = HERE / "resume.yml") -> Path:
    data = strip_hidden(yaml.safe_load(source.read_text("utf-8")))

    # One "Awards & Publications" list, newest first (publications lead ties,
    # matching the LaTeX order).
    honors = [dict(p, kind="publication") for p in data.get("publications", [])]
    honors += [dict(a, kind="award") for a in data.get("awards", [])]
    honors.sort(key=lambda h: (-year_of(h), h["kind"] != "publication"))

    env = Environment(
        loader=FileSystemLoader(HERE / "templates"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters.update(date=fmt_date, duration=make_duration(today), links=links)
    env.tests["linked"] = has_links
    env.globals["year_of"] = year_of

    html = env.get_template("resume.html.j2").render(r=data, honors=honors)

    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html, "utf-8")
    shutil.copy(HERE / "static" / "style.css", out / "style.css")
    return out / "index.html"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=HERE / "resume.yml")
    ap.add_argument("--out", type=Path, default=Path("_site"))
    ap.add_argument("--today", help="YYYY-MM used for 'Present' durations (default: now)")
    args = ap.parse_args()
    now = dt.date.today()
    today = parse_ym(args.today) if args.today else (now.year, now.month)
    print(f"wrote {build(args.out, today, args.data)}")


if __name__ == "__main__":
    main()
