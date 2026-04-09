from datetime import datetime
from html import escape


def _build_comment_cards(data: list[dict], cluster: str) -> str:
    cards: list[str] = []
    for item in data:
        if item.get("cluster") != cluster:
            continue

        photo = escape(item.get("photo", "https://via.placeholder.com/50"))
        user = escape(item.get("user", "@unknown"))
        comment = escape(item.get("comment", ""))
        stamp = escape(item.get("time", "N/A"))
        cards.append(
            f'<div class="card"><img src="{photo}" style="width:30px; border-radius:50%;"> '
            f'<b>{user}</b> <small>({stamp})</small><br><i style="font-size:0.9em;">"{comment}"</i></div>'
        )
    return "".join(cards)


def build_forensic_report_html(
    meta_info: dict,
    publisher_photo: str,
    bridge_created_on: str,
    bridge_posted_at: str,
    comments: list[dict],
) -> str:
    title = escape(meta_info.get("title", "-"))
    description = escape((meta_info.get("desc_long", "-") or "-")[:300])
    keywords = escape(meta_info.get("keywords", "-"))
    publisher_photo_safe = escape(publisher_photo)

    return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset=\"UTF-8\">
    <title>Sentinel Forensic Report</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; background: #f4f7f6; padding: 25px; }}
        .summary {{ background: white; border-radius: 15px; padding: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); border-top: 8px solid #0d47a1; margin-bottom: 25px; }}
        .bridge-table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        .bridge-table td {{ padding: 10px; border: 1px solid #eee; font-size: 0.9em; }}
        .val-label {{ background: #e3f2fd; font-weight: bold; width: 30%; }}
        .val-data {{ color: #b71c1c; font-weight: bold; }}
        .grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
        .col {{ background: #eceff1; padding: 15px; border-radius: 10px; }}
        .card {{ background: white; border-radius: 8px; padding: 12px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }}
        .generated {{ margin-top: 18px; color: #666; font-size: 0.8em; }}
    </style>
</head>
<body>
    <div class=\"summary\">
        <div style=\"display: flex; gap: 20px;\">
            <img src=\"{publisher_photo_safe}\" style=\"width:100px; height:100px; border-radius:50%;\">
            <div>
                <h2 style=\"margin:0;\">{title}</h2>
                <p style=\"font-size:0.85em; color:#666;\">{description}...</p>
            </div>
        </div>
        <table class=\"bridge-table\">
            <tr><td class=\"val-label\">Social Blade (Created On)</td><td class=\"val-data\">{escape(bridge_created_on)}</td></tr>
            <tr><td class=\"val-label\">Urlebird (Posted At)</td><td class=\"val-data\">{escape(bridge_posted_at)}</td></tr>
            <tr><td class=\"val-label\">Keywords</td><td>{keywords}</td></tr>
        </table>
        <div class=\"generated\">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
    </div>
    <div class=\"grid\">
        <div class=\"col\">
            <h3 style=\"color:#d32f2f; text-align:center;\">PENYERANG</h3>
            {_build_comment_cards(comments, 'Penyerang')}
        </div>
        <div class=\"col\">
            <h3 style=\"color:#2e7d32; text-align:center;\">PEMBELA</h3>
            {_build_comment_cards(comments, 'Pembela / Buzzer')}
        </div>
        <div class=\"col\">
            <h3 style=\"color:#f57c00; text-align:center;\">NETRAL</h3>
            {_build_comment_cards(comments, 'Skeptis / Netral')}
        </div>
    </div>
</body>
</html>
"""
