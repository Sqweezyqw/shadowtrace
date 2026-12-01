
from html import escape
from datetime import datetime, timezone

from .engine import confidence_note


LABELS = {
    "name": "Имя / ФИО",
    "username": "Username",
    "email": "Email",
    "phone": "Телефон",
    "website": "Сайт",
    "keywords": "Ключевые слова",
}


def format_checks(checks):
    lines = []

    for key, value in checks.items():
        lines.append(f"{key.upper()}:")

        if not isinstance(value, dict):
            lines.append(str(value))
            continue

        for check, result in value.items():
            lines.append(f"  {check}: {result}")

    return "\n".join(lines) if lines else "Проверки не проводились."


def build_text(fields, data):
    results = data.get("results", [])
    checks = data.get("checks", {})

    lines = [
        "SHADOWTRACE — DIGITAL INTELLIGENCE REPORT",
        "=" * 48,
        "Время UTC: " + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "",
        "ВХОДНЫЕ ДАННЫЕ",
    ]

    for key, value in fields.items():
        if value and value.strip():
            lines.append(
                f"• {LABELS.get(key, key)}: {value.strip()}"
            )

    lines.extend([
        "",
        "РЕЗУЛЬТАТЫ",
        "-" * 30,
        confidence_note(results),
        f"Найдено публичных страниц: {len(results)}",
        "",
        "ИСТОЧНИКИ",
        "-" * 30,
    ])

    for index, item in enumerate(results, 1):
        lines.extend([
            f"{index}. {item.get('title', 'Без названия')}",
            f"URL: {item.get('url', '')}",
            f"Описание: {item.get('snippet', '')}",
            f"Запрос: {item.get('matched_query', '')}",
            "",
        ])

    lines.extend([
        "ТЕХНИЧЕСКИЕ ПРОВЕРКИ",
        "-" * 30,
        format_checks(checks),
        "",
        "МЕТОДОЛОГИЯ",
        "-" * 30,
        "Использовались общедоступные веб-страницы.",
        "Совпадение имени или никнейма не доказывает личность.",
        "DNS-проверка не подтверждает владельца домена.",
        "Проверка email не подтверждает владельца адреса.",
        "Слитые базы и закрытые персональные источники не использовались.",
        "",
        "SHADOWTRACE — DIGITAL FOOTPRINT INTELLIGENCE",
    ])

    return "\n".join(lines)


def build_html(fields, data):
    report = build_text(fields, data)

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SHADOWTRACE Report</title>
<style>
* {{
    box-sizing: border-box;
}}
body {{
    margin: 0;
    padding: 24px;
    background: #080d19;
    color: #e8eefc;
    font-family: Arial, sans-serif;
}}
main {{
    max-width: 950px;
    margin: 30px auto;
    padding: 32px;
    background: #111a2d;
    border: 1px solid #293754;
    border-radius: 18px;
}}
h1 {{
    color: #8ab4ff;
    letter-spacing: 2px;
}}
.subtitle {{
    color: #8b9bb8;
    margin-bottom: 30px;
}}
pre {{
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    line-height: 1.7;
    font-size: 14px;
}}
footer {{
    margin-top: 30px;
    padding-top: 18px;
    border-top: 1px solid #293754;
    color: #8190aa;
    font-size: 12px;
}}
</style>
</head>
<body>
<main>
<h1>SHADOWTRACE</h1>
<div class="subtitle">DIGITAL FOOTPRINT INTELLIGENCE</div>
<pre>{escape(report)}</pre>
<footer>
SHADOWTRACE · Public-source research report
</footer>
</main>
</body>
</html>"""
