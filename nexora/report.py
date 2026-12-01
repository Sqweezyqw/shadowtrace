
from html import escape
from datetime import datetime, timezone

from .engine import confidence_note


LABELS = {
    "name": "Имя / ФИО",
    "username": "Username",
    "email": "Email",
    "phone": "Телефон",
    "website": "Сайт",
    "keywords": "Ключевые слова"
}


def build_text(fields, data):
    lines = [
        "SHADOWTRACE — DIGITAL INTELLIGENCE REPORT",
        "=" * 42,
        "Время UTC: " + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "",
        "ВХОДНЫЕ ДАННЫЕ"
    ]

    for key, value in fields.items():
        if value.strip():
            lines.append(f"• {LABELS.get(key, key)}: {value.strip()}")

    results = data.get("results", [])

    lines.extend([
        "",
        "РЕЗУЛЬТАТЫ",
        confidence_note(results),
        f"Найдено страниц: {len(results)}",
        "",
        "ИСТОЧНИКИ"
    ])

    for index, item in enumerate(results, 1):
        lines.extend([
            f"{index}. {item.get('title', 'Без названия')}",
            item.get("url", ""),
            item.get("snippet", ""),
            "Поисковый запрос: " + item.get("matched_query", ""),
            ""
        ])

    lines.extend([
        "ТЕХНИЧЕСКИЕ ПРОВЕРКИ",
        str(data.get("checks", {})),
        "",
        "МЕТОДОЛОГИЯ",
        "Использовались общедоступные веб-страницы.",
        "Совпадение имени или никнейма не доказывает личность.",
        "Техническая проверка email не подтверждает владельца адреса.",
        "Слитые базы и закрытые персональные источники не использовались."
    ])

    return "\n".join(lines)


def build_html(fields, data):
    report = build_text(fields, data)
    safe_report = escape(report).replace("\n", "<br>")

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SHADOWTRACE Report</title>
<style>
body {{
    margin: 0;
    padding: 24px;
    background: #0b1020;
    color: #e8eefc;
    font-family: Arial, sans-serif;
}}
main {{
    max-width: 900px;
    margin: 30px auto;
    padding: 30px;
    background: #141d33;
    border: 1px solid #293754;
    border-radius: 18px;
}}
h1 {{ color: #8ab4ff; }}
pre {{
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    line-height: 1.7;
}}
</style>
</head>
<body>
<main>
<h1>SHADOWTRACE</h1>
<p>Digital Footprint Intelligence</p>
<pre>{escape(report)}</pre>
</main>
</body>
</html>"""

