#!/usr/bin/env python3
"""Check the figures in docs/WHITEPAPER.md, draw its chart and make a printable page.

  python tools/build_whitepaper.py page.html
Then print page.html to PDF with any browser. Standard library only.
"""
import html, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from emission import COIN, CAP, YEAR_BLOCKS, report, supply_through

TEXT = (ROOT / "docs/WHITEPAPER.md").read_text(encoding="utf8")


def attacker(q, z):
    """Chance that an attacker with share q catches up from z blocks behind (Bitcoin paper, section 11)."""
    lam, total = z * q / (1 - q), 1.0
    for k in range(z + 1):
        total -= math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1)) * (1 - (q / (1 - q)) ** (z - k))
    return total


def check():
    def need(row):
        assert row in TEXT, f"not in the paper: {row}"
    for q in (10, 20, 30, 40):
        z = next(z for z in range(1, 500) if attacker(q / 100, z) < 0.001)
        need(f"| {q} % | {z} | {z} minutes |")
    r = report("paper", 5 * COIN, 2_100_000)
    for y, v in r["percent_issued_by_year"].items():
        need(f"| {y} year{'s' if y != '1' else ''} | {v:.2f} % |")
    need(r["total_qilvano"].rstrip("0")[:2] + ",999,994.727 QLVN"); assert r["total_units"] == 2099999472700000
    need(f"about {round(r['end_years'])} years")
    need(f"about {round(80 * YEAR_BLOCKS / 1e6)} MB a year"); need(f"about {round(8 * YEAR_BLOCKS / 1e6)} MB")
    sim = json.loads((ROOT / "test-results/difficulty.json").read_text())["results"]
    n = lambda rule, case: (lambda v: f"{v:,}" + (" or more" if v >= 2000 else ""))(sim[rule][case]["blocks_in_day_after"])
    for label, rule in (("Bitcoin, every 2,016 blocks", "bitcoin2016"), ("Bitcoin's method, every 144 blocks", "bitcoin144"),
                        ("ASERT [6]", "asert"), ("Qilvano", "damped")):
        need(f"| {label} | {n(rule, 'departure_x20')} | {n(rule, 'outage_10_days')} |")
    need(f"about {round(sim['damped']['future_stamps_30pct']['mean_s'])} seconds per block"); need(f"about {round(sim['damped']['future_stamps_30pct_limit_30min']['mean_s'])} seconds")


def chart():
    W, H, L, R, T, B = 660, 300, 52, 20, 34, 44
    x = lambda y: L + (W - L - R) * y / 40
    y = lambda p: T + (H - T - B) * (1 - p / 100)
    pct = lambda yr: 100 * supply_through(int(yr * YEAR_BLOCKS), 5 * COIN, 2_100_000) / CAP
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12" role="img" aria-label="Share of the 21 million coins issued over 40 years">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="{L}" y="16" fill="#0b0b0b" font-weight="600">Share of the 21 million coins issued, by year</text>']
    for p in (0, 25, 50, 75, 100):
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{y(p):.1f}" y2="{y(p):.1f}" stroke="{"#c3c2b7" if p == 0 else "#e1e0d9"}"/>'
                 f'<text x="{L-8}" y="{y(p)+4:.1f}" text-anchor="end" fill="#52514e">{p} %</text>')
    for yr in range(0, 41, 4):
        o.append(f'<text x="{x(yr):.1f}" y="{H-B+18}" text-anchor="middle" fill="#52514e">{yr}</text>')
    o.append(f'<text x="{(L+W-R)/2:.0f}" y="{H-6}" text-anchor="middle" fill="#52514e">Years after the start, with 60-second blocks</text>')
    o.append('<path fill="none" stroke="#2a78d6" stroke-width="2" stroke-linejoin="round" d="M' + " L".join(f"{x(i/4):.1f},{y(pct(i/4)):.1f}" for i in range(161)) + '"/>')
    for yr in (4, 8, 20):
        o.append(f'<circle cx="{x(yr):.1f}" cy="{y(pct(yr)):.1f}" r="4" fill="#2a78d6" stroke="#fff" stroke-width="2"/>'
                 f'<text x="{x(yr)+9:.1f}" y="{y(pct(yr))+16:.1f}" fill="#0b0b0b">{pct(yr):.2f} % after {yr} years</text>')
    return "\n".join(o) + "\n</svg>\n"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", t)
    return t.replace(" %", "&nbsp;%")


def page(svg):
    out = []
    for b in re.split(r"\n\n+", TEXT.strip()):
        if b.startswith("```"): out.append("<pre>" + html.escape(b.strip("`").strip("\n")) + "</pre>")
        elif b.startswith("# "): out.append(f"<h1>{inline(b[2:])}</h1>")
        elif b.startswith("## "): out.append(f"<h2>{inline(b[3:])}</h2>")
        elif b.startswith("!["): out.append(f"<figure>{svg}</figure>")
        elif b.startswith("|"):
            rows = [[inline(c.strip()) for c in r.strip("|").split("|")] for r in b.split("\n")]
            cell = lambda tag, r: "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>"
            out.append("<table>" + cell("th", rows[0]) + "".join(cell("td", r) for r in rows[2:]) + "</table>")
        elif b.startswith("- "): out.append("<ul>" + "".join(f"<li>{inline(i[2:])}</li>" for i in b.split("\n")) + "</ul>")
        elif b.startswith("1. "): out.append("<ol>" + "".join(f"<li>{inline(i.split('. ', 1)[1])}</li>" for i in b.split("\n")) + "</ol>")
        elif b.startswith("**Abstract"): out.append(f'<p class="abstract">{inline(b)}</p>')
        elif b.startswith("Qilvano developers."): out.append(f'<p class="by">{inline(b)}</p>')
        else: out.append(f"<p>{inline(b)}</p>")
    css = """@page{size:A4;margin:22mm 24mm 20mm;@bottom-center{content:counter(page);font:9pt Georgia,serif}}
body{font:10.8pt/1.45 Georgia,'Times New Roman',serif;color:#111;max-width:162mm;margin:0 auto}
h1{font-size:18pt;text-align:center;margin:6mm 8mm 3mm;line-height:1.25;text-wrap:balance}.by{text-align:center;margin-bottom:8mm}
.abstract{margin:0 10mm 7mm;font-size:10.2pt}h2{font-size:12.5pt;margin:7mm 0 2mm;break-after:avoid}p{margin:0 0 3mm;orphans:3;widows:3}
table{border-collapse:collapse;margin:3mm auto 5mm;font-size:9.8pt;break-inside:avoid}th,td{padding:1.1mm 4mm;border-bottom:.3pt solid #bbb;text-align:right;font-variant-numeric:lining-nums tabular-nums}
th{border-bottom:.8pt solid #111;vertical-align:bottom}th:first-child,td:first-child{text-align:left}
pre{font:9pt/1.5 Consolas,monospace;margin:3mm 8mm 5mm;break-inside:avoid}code{font:.92em Consolas,monospace}figure{margin:4mm 0 5mm;break-inside:avoid}svg{width:100%}li{margin-bottom:1.2mm}"""
    return f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Qilvano: peer-to-peer electronic cash with one-minute blocks</title><style>{css}</style><body>{"".join(out)}</body></html>'


if __name__ == "__main__":
    check(); print("every figure matches the tools")
    svg = chart(); (ROOT / "docs/whitepaper-supply.svg").write_text(svg, encoding="utf8", newline="\n")
    pathlib.Path(sys.argv[1]).write_text(page(svg), encoding="utf8", newline="\n")
