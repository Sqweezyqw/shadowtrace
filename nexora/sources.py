
import socket
from urllib.parse import urlparse
from ddgs import DDGS


def search_public_web(query: str, limit: int = 8):
    """Поиск по общедоступным веб-страницам."""
    results = []

    with DDGS() as ddgs:
        for item in ddgs.text(query, max_results=limit):
            results.append({
                "title": (item.get("title") or "Без заголовка")[:250],
                "url": item.get("href") or "",
                "snippet": (item.get("body") or "")[:700]
            })

    return results


def domain_check(value: str):
    """Проверка DNS домена."""
    candidate = value.strip()

    if "://" not in candidate:
        candidate = "https://" + candidate

    host = urlparse(candidate).hostname

    if not host:
        return {"ok": False, "detail": "Некорректный домен"}

    try:
        records = socket.getaddrinfo(host, None)
        ips = sorted({record[4][0] for record in records})

        return {
            "ok": True,
            "host": host,
            "ips": ips
        }

    except OSError:
        return {
            "ok": False,
            "host": host,
            "detail": "DNS-записи не найдены"
        }


def validate_email(email: str):
    """Проверка формата и DNS домена email."""
    if "@" not in email:
        return {"format": False}

    local, domain = email.rsplit("@", 1)

    if not local or "." not in domain:
        return {"format": False}

    try:
        socket.getaddrinfo(domain, 25)
        dns_ok = True
    except OSError:
        dns_ok = False

    return {
        "format": True,
        "domain": domain,
        "dns": dns_ok
    }

