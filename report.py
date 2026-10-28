from collections import Counter
from html import escape
from pathlib import Path

from rules import KINDS


def window(alert):
    start = alert.start.strftime("%Y-%m-%d %H:%M:%S")
    if alert.start == alert.end:
        return start
    ending = "%H:%M:%S" if alert.start.date() == alert.end.date() else "%Y-%m-%d %H:%M:%S"
    return start + " to " + alert.end.strftime(ending)


def counts(alerts):
    by_kind = Counter(alert.kind for alert in alerts)
    return [(kind, by_kind[kind]) for kind in KINDS]


def console(export, alerts, limit):
    lines = [
        f"{export.label} | Read {len(export.flows):,} of {export.records:,} flow records",
        f"{export.sources:,} sources | {export.period}",
        f"{len(export.issues):,} row warnings | {len(alerts):,} alerts in this selection",
        " | ".join(f"{kind}: {count:,}" for kind, count in counts(alerts)),
    ]
    lines.extend(f"{window(a)} | {a.kind} | {a.host} | {a.reason}" for a in alerts[:limit])
    if not alerts:
        lines.append("No alerts in this selection.")
    elif len(alerts) > limit:
        lines.append(f"{len(alerts) - limit:,} more in the report.")
    return "\n".join(lines)


def card(label, count):
    return f"<div><span>{escape(label)}</span><strong>{count:,}</strong></div>"


def row(alert):
    cells = [window(alert), alert.kind, alert.host, alert.reason]
    columns = "".join(f"<td>{escape(cell)}</td>" for cell in cells)
    lines = ", ".join(str(line) for line in alert.lines)
    return (
        f"<tr>{columns}<td><details><summary>{len(alert.lines)} CSV line(s)</summary>"
        f"{lines}</details></td></tr>"
    )


def alert_table(alerts):
    if not alerts:
        return "<p>No alerts in this selection.</p>"
    headers = ("Time (UTC)", "Type", "Source", "Reason", "Evidence")
    head = "".join(f'<th scope="col">{column}</th>' for column in headers)
    body = "\n".join(row(alert) for alert in alerts)
    return (
        '<div class="table-scroll" role="region" tabindex="0" aria-label="Alert table">'
        f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def warnings(export):
    if not export.issues:
        return ""
    items = "\n".join(
        f"<li>CSV line {line}: {escape(reason)}</li>"
        for line, reason in export.issues[:50]
    )
    extra = len(export.issues) - 50
    remainder = f"<p>{extra:,} additional warnings.</p>" if extra > 0 else ""
    return f"<section><h2>Row warnings</h2><ul>{items}</ul>{remainder}</section>"


def write_html(path, export, alerts):
    cards = [
        card("Flows loaded", len(export.flows)),
        card("Sources", export.sources),
        *(card(kind, count) for kind, count in counts(alerts)),
    ]
    style = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Network Watch</title>
<style>{style}</style>
</head>
<body>
<header><div class="inner">
<h1>Network Watch</h1>
<p>{escape(export.label)}</p>
</div></header>
<main class="inner">
<div class="cards">{"".join(cards)}</div>
<p class="range">{escape(export.period)}</p>
<section>
<h2>Alerts</h2>
{alert_table(alerts)}
</section>
{warnings(export)}
</main>
</body>
</html>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")
