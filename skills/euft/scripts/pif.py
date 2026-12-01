#!/usr/bin/env python3
"""Two-page partner profile (PIF) for EU consortia, from a JSON file: HTML, then an A4 PDF.
Part of the /euft skill: https://github.com/Beresol-BV/euft_claude_skill (MIT). Unofficial; not affiliated with the
European Commission.

Usage: python3 -I pif.py <pif.json> <outDir> [--html-only]
Page 1 presents the organisation; page 2 gives coordinators the data they type into the proposal
forms, in the order of the Horizon Europe application form Part A, section 3 (organisation from the
PIC, role, team, up to 5 achievements, up to 5 previous projects or activities, infrastructure,
languages and data), plus a paste-ready Part B "capacity of the participant" paragraph.

Refuses to build when a text has an em dash or a "TODO" left in it, or when a list exceeds the form's
limit (5 achievements, 5 previous activities). Never put invented facts in the JSON: a gap stays a gap.
The PDF needs Python Playwright (pip install playwright; python -m playwright install chromium). Without it, or with
--html-only, the HTML is written and can be printed to PDF from any browser (A4, background graphics on).
"""
import html, json, pathlib, re, sys

LIMITS = {"achievements": 5, "previous": 5}


def esc(s):
    """Escape, then allow **bold** and [text](url)."""
    s = html.escape(str(s))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def check(d):
    problems, flat = [], json.dumps({k: v for k, v in d.items() if not k.startswith("_")}, ensure_ascii=False)
    if "\u2014" in flat:  # em dash
        problems.append("em dash in the text")
    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if not k.startswith("_"):  # "_note" and other comment keys are not printed
                    walk(v, f"{path}.{k}" if path else k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]")
        elif isinstance(x, str) and "TODO" in x:
            problems.append(f"{path}: {x[x.index('TODO'):][:90]}")
    walk(d, "")
    for k, n in LIMITS.items():
        if len(d.get(k, [])) > n:
            problems.append(f"{k}: {len(d[k])} items, the form takes {n}")
    for k in ["legal_name", "pic", "registration", "contact_name", "email", "website"]:
        if not d.get("org", {}).get(k):
            problems.append(f"org.{k} missing")
    return problems


def build(d, base):
    b, o = d["brand"], d["org"]
    acc, dark, soft = b.get("accent", "#2563eb"), b.get("dark", "#1e293b"), b.get("soft", "#eef2ff")
    font = b.get("font", "Inter")  # any Google Fonts family
    logo = (base / b["logo"]).resolve() if b.get("logo") else None
    logo_html = f'<img src="file://{logo}" style="height:{b.get("logo_height_mm", 11)}mm">' if logo else ""
    ft = f"https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/how-to-participate/org-details/{o['pic']}"
    css = f"""
@import url('https://fonts.googleapis.com/css2?family={font.replace(' ', '+')}:wght@400;600;700&display=swap');
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: '{font}', -apple-system, Arial, sans-serif; color: #1f2937; font-size: 9.1pt; line-height: 1.36; }}
.page {{ width: 210mm; height: 297mm; display: flex; flex-direction: column; page-break-after: always; overflow: hidden; }}
.page:last-child {{ page-break-after: auto; }}
.rule {{ height: 5px; background: linear-gradient(90deg, {acc}, {b.get('accent2', acc)}); }}
header {{ background: {b.get('header_bg', soft)}; color: {dark}; padding: 7mm 14mm 5.5mm; display: flex; align-items: center; gap: 14px; }}
header.small {{ padding: 4.5mm 14mm 4mm; }}
header h1 {{ margin: 0; font-size: 19pt; letter-spacing: .2px; }} header.small h1 {{ font-size: 14pt; }}
header .sub {{ font-size: 9.5pt; margin-top: 2px; color: {dark}; opacity: .85; }}
header .right {{ margin-left: auto; text-align: right; font-size: 8.6pt; line-height: 1.5; }}
main {{ padding: 5mm 14mm 0; flex: 1; }}
.lead {{ font-size: 11pt; color: {dark}; margin: 0 0 3mm; line-height: 1.3; }}
.tiles {{ display: grid; grid-template-columns: repeat({max(1, min(4, len(d.get('figures', []))))}, 1fr); gap: 3mm; margin: 0 0 1.5mm; }}
.tile {{ background: {soft}; border-radius: 6px; padding: 3mm 2mm; text-align: center; }}
.tile b {{ display: block; font-size: 15.5pt; color: {acc}; line-height: 1.1; }}
.tile span {{ font-size: 8pt; color: #4b5563; }}
.asof {{ font-size: 7.2pt; color: #6b7280; text-align: right; margin-bottom: 2mm; }}
h2 {{ font-size: 10.5pt; color: {dark}; margin: 3.2mm 0 1.4mm; }}
h3 {{ font-size: 9.4pt; color: {dark}; margin: 2.6mm 0 1.2mm; }}
p {{ margin: 0 0 2mm; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }}
ul {{ margin: 0; padding-left: 4.2mm; }} li {{ margin-bottom: 1mm; }}
.box {{ border-left: 4px solid {acc}; background: #f7f8fb; padding: 3mm 4mm; border-radius: 4px; margin-top: 2mm; }}
a {{ color: {acc}; text-decoration: none; font-weight: 600; }}
footer {{ padding: 3mm 14mm 5mm; font-size: 8.4pt; color: #374151; }}
footer .links a {{ margin-right: 4mm; }}
.p2 {{ font-size: 8.3pt; line-height: 1.32; }}
.p2 h3:first-child {{ margin-top: 0; }}
table.kv {{ width: 100%; border-collapse: collapse; }}
table.kv td {{ padding: .8mm 1.5mm; vertical-align: top; border-bottom: 1px solid #e5e7eb; }}
table.kv td:first-child {{ color: #4b5563; width: 34%; white-space: nowrap; }}
.tag {{ display: inline-block; font-size: 7pt; font-weight: 700; color: #fff; background: {acc}; border-radius: 3px; padding: 0 1.4mm; margin-right: 1.2mm; }}
.paste {{ border: 1.5px dashed {acc}; border-radius: 6px; padding: 2.5mm 3.5mm; background: {soft}; }}
.note {{ font-size: 7.4pt; color: #6b7280; }}
"""
    short = o.get("short_name") or o["legal_name"]
    right = f"{esc(o['legal_name'])}, {esc(o.get('city', ''))} · PIC {o['pic']}<br>{esc(o['email'])} · {esc(o['website'].replace('https://', ''))}"
    tiles = "".join(f'<div class="tile"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in d.get("figures", []))
    asof = f'<div class="asof">{esc(d["figures_source"])}</div>' if d.get("figures_source") else ""
    ex = d.get("example") or {}
    example = (f'<h2>{esc(ex["title"])}</h2><p>{esc(ex["text"])}</p>' + (f'<p><a href="{ex["url"]}">{esc(ex["url"].split("//")[-1])}</a></p>' if ex.get("url") else "")
               + (f'<div class="box">{esc(ex["box"])}</div>' if ex.get("box") else "")) if ex else ""
    pilot = d.get("pilot") or {}
    pilot_html = f'<h2>{esc(pilot["title"])}</h2>{ul(pilot["items"])}' if pilot else ""
    team = " ".join(f"<b>{esc(t['name'])}</b>, {esc(t['role'])}: {esc(t['expertise'])}." for t in d.get("team", []))
    links = "".join(f'<a href="{u}">{esc(l)}</a>' for l, u in d.get("links", []))

    page1 = f"""<div class="page"><div class="rule"></div>
<header>{logo_html}<div><h1>{esc(short)}</h1><div class="sub">Partner profile for EU projects</div></div><div class="right">{right}</div></header>
<main>
<p class="lead">{esc(d['lead'])}</p>
{f'<div class="tiles">{tiles}</div>' if tiles else ''}{asof}
<h2>What {esc(short)} is</h2><p>{esc(d['what'])}</p>
<div class="cols"><div><h2>What {esc(short)} brings to a consortium</h2>{ul(d['brings'])}</div><div>{example}</div></div>
<div class="cols" style="margin-top:1mm"><div>{pilot_html}</div><div>{('<h2>' + esc(d['side']['title']) + '</h2>' + ul(d['side']['items'])) if d.get('side') else ''}</div></div>
<h2>Team</h2><p>{team}</p>
<p>{esc(d.get('credentials', ''))} Registered on the EU Funding &amp; Tenders Portal: <a href="{ft}">PIC {o['pic']}</a>. Data for your proposal forms on page 2.</p>
</main>
<footer><div class="links">{links}</div><div style="margin-top:1.5mm">{esc(o['contact_name'])} · {esc(o['email'])} · {esc(o['website'].replace('https://', ''))}</div></footer>
<div class="rule"></div></div>"""

    kv = [("Legal name / short name", f"{o['legal_name']} / {short}"), ("PIC", f"[{o['pic']}]({ft}) (Participant Register)"),
          ("VAT", o.get("vat", "")), ("Legal form", o.get("legal_form", "")), ("Registration", o["registration"]),
          ("Address", o.get("address", "")), ("Legal statuses", o.get("statuses", "")), ("Gender equality plan", o.get("gep", "")),
          ("Department", o.get("department", "Same as organisation")),
          ("Main contact", f"{o['contact_name']}, {o.get('contact_role', '')}\n{o['email']}" + (f" · {o['phone']}" if o.get("phone") else ""))]
    rows = "".join(f"<tr><td>{esc(k)}</td><td>{esc(v).replace(chr(10), '<br>')}</td></tr>" for k, v in kv if v)
    ach = "".join(f'<p><span class="tag">{esc(a["tag"])}</span><b>{esc(a["title"])}</b> {esc(a["text"])}</p>' for a in d.get("achievements", []))
    page2 = f"""<div class="page"><div class="rule"></div>
<header class="small">{logo_html.replace(f'{b.get("logo_height_mm", 11)}mm', '8mm')}<div><h1>{esc(short)}: data for your proposal forms</h1><div class="sub">In the order of the Horizon Europe application form, Part A, section 3 (participants)</div></div>
<div class="right">PIC {o['pic']}<br>{esc(o['email'])}</div></header>
<main class="p2"><div class="cols"><div>
<h3>Organisation (read from the PIC)</h3><table class="kv">{rows}</table>
<h3>Role of the organisation (form options)</h3>{ul(d['roles'])}
<p style="margin-top:1.5mm">{esc(d.get('participation', ''))}</p>
<h3>Team</h3><p>{esc(d.get('team_text', ''))}</p>
<h3>Languages, data access and GDPR</h3>{ul(d.get('languages_data', []))}
</div><div>
<h3>Up to 5 achievements relevant to the call</h3>{ach}
<h3>Previous projects or activities</h3>{ul(d.get('previous', []))}
<h3>Significant infrastructure</h3><p>{esc(d.get('infrastructure', ''))}</p>
<h3>For Part B: capacity of the participant (paste-ready)</h3><div class="paste">{esc(d['partb'])}</div>
<p class="note" style="margin-top:2mm">{esc(d.get('note', ''))}</p>
</div></div></main><div class="rule"></div></div>"""
    title = f"{short} partner profile"
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title><style>{css}</style></head><body>{page1}{page2}</body></html>'


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 2:
        sys.exit(__doc__)
    src, out = pathlib.Path(a[0]).resolve(), pathlib.Path(a[1]).resolve()
    d = json.loads(src.read_text(encoding="utf-8"))
    problems = check(d)
    if problems:
        sys.exit("NOT BUILT, fix pif.json first:\n- " + "\n- ".join(problems))
    out.mkdir(parents=True, exist_ok=True)
    stem = d.get("file_stem", "partner-profile")
    h = out / f"{stem}.html"
    h.write_text(build(d, src.parent), encoding="utf-8")
    print("written", h)
    if "--html-only" in sys.argv:
        return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright not installed: open the HTML in a browser and print it to PDF (A4, background graphics on).")
        return
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page()
        pg.goto(f"file://{h}", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.pdf(path=str(out / f"{stem}.pdf"), print_background=True, prefer_css_page_size=True)
        n = pg.evaluate("document.querySelectorAll('.page').length")
        over = pg.evaluate("[...document.querySelectorAll('.page')].map(p => p.scrollHeight > p.clientHeight + 1)")
        br.close()
    print("written", out / f"{stem}.pdf", "| pages", n, "| overflow per page", over)
    if any(over):
        print("WARNING: text runs past the bottom of a page: shorten it, then rebuild and look at both pages")


if __name__ == "__main__":
    main()
