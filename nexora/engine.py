
from urllib.parse import urlparse

from .sources import (
    search_public_web,
    domain_check,
    validate_email
)


def make_queries(fields):
    queries = []

    name = fields.get("name", "").strip()
    username = fields.get("username", "").strip().lstrip("@")
    website = fields.get("website", "").strip()
    keywords = fields.get("keywords", "").strip()

    if name:
        queries.append(f'"{name}"')

    if username:
        queries.append(f'"{username}"')
        queries.append(f'"@{username}"')

    if website:
        candidate = website if "://" in website else "https://" + website
        host = urlparse(candidate).hostname

        if host:
            queries.append(f"site:{host}")

    if keywords:
        queries.append(keywords)

    return list(dict.fromkeys(queries))


def investigate(fields, limit=8):
    results = []
    seen_urls = set()
    errors = []

    queries = make_queries(fields)

    for query in queries:
        try:
            found = search_public_web(query, limit)

            for item in found:
                url = item.get("url", "").strip()

                if not url or url in seen_urls:
                    continue

                seen_urls.add(url)

                item["matched_query"] = query
                results.append(item)

        except Exception as exc:
            errors.append(str(exc)[:200])

    checks = {}

    website = fields.get("website", "").strip()
    email = fields.get("email", "").strip()

    if website:
        checks["website"] = domain_check(website)

    if email:
        checks["email"] = validate_email(email)

    return {
        "results": results,
        "checks": checks,
        "queries": queries,
        "errors": errors
    }


def confidence_note(results):
    if not results:
        return "Публичные совпадения не найдены."

    domains = set()

    for item in results:
        host = urlparse(item.get("url", "")).hostname

        if host:
            domains.add(host.lower().removeprefix("www."))

    return (
        f"Найдено {len(results)} страниц "
        f"на {len(domains)} доменах. "
        "Это поисковые совпадения, а не доказательство "
        "принадлежности профилей одному человеку."
    )
