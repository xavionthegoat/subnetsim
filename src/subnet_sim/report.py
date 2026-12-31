"""Self-contained HTML report (no external assets)."""
import html, json

def render_html(sc, result, findings) -> str:
    rows = "".join(
        f"<tr><td>{m['uid']}</td><td>{m['quality']:.2f}</td><td>{m['rank']:.4f}</td>"
        f"<td>{m['emission']:.2f}</td><td>{html.escape(m['owner'] or '-')}</td></tr>"
        for m in sorted(result["miners"], key=lambda x: -x["emission"]))
    items = "".join(f"<li><code>{html.escape(json.dumps(f))}</code></li>" for f in findings) \
        or "<li>No anomalies detected.</li>"
    return f"""<!doctype html><meta charset="utf-8"><title>SubnetSim report</title>
<style>body{{font-family:system-ui;margin:2rem;background:#0b1020;color:#e8ecf8}}
table{{border-collapse:collapse}}td,th{{border:1px solid #334;padding:.4rem .8rem}}
code{{color:#9fd0ff}}</style>
<h1>SubnetSim incentive stress report</h1>
<p>Fairness gap: <b>{result['fairness_gap']:.4f}</b> (0 = emissions track true quality) ·
Rounds: {result['rounds']} · Miners: {len(sc.miners)} · Validators: {len(sc.validators)}</p>
<table><tr><th>uid</th><th>quality</th><th>rank</th><th>emission</th><th>owner</th></tr>{rows}</table>
<h2>Anomalies ({len(findings)})</h2><ul>{items}</ul>
<p><small>Simplified Yuma-style model for pre-launch mechanism testing; not a chain replica.</small></p>"""
