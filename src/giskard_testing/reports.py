"""Portable JSON/HTML evaluation reports; native scan HTML remains Giskard-owned."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Iterable, Mapping


def write_json(path: str | Path, payload: Mapping[str, Any]) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return target


def write_evaluation_html(
    path: str | Path,
    *,
    title: str,
    rows: Iterable[Mapping[str, Any]],
    summary: Mapping[str, Any],
) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    body_rows = []
    for row in rows:
        status = "PASS" if row.get("passed") else "FAIL"
        body_rows.append(
            "<tr>"
            f"<td>{html.escape(str(row.get('id', '')))}</td>"
            f"<td>{html.escape(str(row.get('criterion', row.get('category', ''))))}</td>"
            f"<td class='{status.lower()}'>{status}</td>"
            f"<td>{html.escape(str(row.get('score', '')))}</td>"
            f"<td>{html.escape(str(row.get('reason', '')))}</td>"
            "</tr>"
        )
    document = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>
body{{font:16px/1.5 system-ui,sans-serif;margin:2rem;max-width:1200px}} table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #d0d7de;padding:.55rem;text-align:left;vertical-align:top}} th{{background:#f6f8fa}}
.pass{{color:#116329;font-weight:700}} .fail{{color:#cf222e;font-weight:700}} code{{background:#f6f8fa;padding:.15rem}}
</style></head><body><h1>{html.escape(title)}</h1>
<p><strong>Summary:</strong> {html.escape(json.dumps(dict(summary), sort_keys=True))}</p>
<table><thead><tr><th>ID</th><th>Criterion</th><th>Status</th><th>Score</th><th>Reason</th></tr></thead>
<tbody>{''.join(body_rows)}</tbody></table></body></html>"""
    target.write_text(document, encoding="utf-8")
    return target

