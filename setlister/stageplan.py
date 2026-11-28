"""Validation and rendering for shared technical riders."""

from html import escape


def valid_plan(plan):
    if not isinstance(plan, dict):
        return False
    for key, limit in (("title", 120), ("contact", 160), ("notes", 1600), ("inputs", 2400)):
        if not isinstance(plan.get(key), str) or len(plan[key]) > limit:
            return False
    positions = plan.get("positions")
    return isinstance(positions, list) and len(positions) <= 40 and all(
        isinstance(item, dict) and type(item.get("slot")) is int and 0 <= item["slot"] < 15
        and all(isinstance(item.get(key), str) and len(item[key]) <= 160
                for key in ("name", "setup", "monitor"))
        for item in positions
    )


def shared_page(band, event, plan, version):
    cells = []
    for slot in range(15):
        people = "".join(
            '<div class="stage-person"><strong>' + escape(item["name"]) + '</strong>'
            '<span>' + escape(item["setup"]) + '</span>'
            + ('<small>Odposlech · ' + escape(item["monitor"]) + '</small>' if item["monitor"] else '')
            + '</div>' for item in plan["positions"] if item["slot"] == slot)
        cells.append('<div class="stage-cell">' + people + '</div>')
    inputs = "".join("<li>" + escape(line.strip()) + "</li>" for line in plan["inputs"].splitlines() if line.strip())
    context = " · ".join(str(event.get(key) or "") for key in ("date", "venue", "city") if event.get(key))
    title = escape(plan["title"] or "Technický rider")
    input_section = '<section><h2>Seznam vstupů</h2><ol class="stage-input-list">' + inputs + '</ol></section>' if inputs else ''
    notes = '<section><h2>Technické požadavky</h2><p class="stage-notes">' + escape(plan["notes"]) + '</p></section>' if plan["notes"] else ''
    contact = '<p><strong>Technický kontakt</strong> · ' + escape(plan["contact"]) + '</p>' if plan["contact"] else ''
    soundcheck = '<p><strong>Zvukovka</strong> · ' + escape(str(event["soundcheck"])) + '</p>' if event.get("soundcheck") else ''
    return f'''<!doctype html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{title} · {escape(band)}</title>
<link rel="stylesheet" href="/styles.css?v={version}"></head>
<body class="stage-public"><main><header><p class="eyebrow">{escape(band)}</p><h1>{title}</h1>
<p>{escape(str(event.get("name") or ""))} · {escape(context)}</p>{soundcheck}{contact}</header>
<section><h2>Rozmístění kapely</h2><div class="stage-grid">{''.join(cells)}</div><p class="stage-audience">Publikum</p></section>
{input_section}{notes}</main></body></html>'''
