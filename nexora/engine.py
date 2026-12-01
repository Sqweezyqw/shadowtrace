
from .sources import (
    search_public_web,
    domain_check,
    validate_email,
)


MAX_RESULTS = 8


def make_queries(fields):
    """Формирует поисковые запросы по введённым данным."""
    queries = []

    name = fields.get("name", "").strip()
    username = fields.get("username", "").strip().lstrip("@")
    email = fields.get("email", "").strip()
    website = fields.get("website", "").strip()
    keywords = fields.get("keywords", "").strip()

    if name:
        queries.append(f'"{name}"')

    if username:
        queries.append(f'"{username}"')

    if email:
        queries.append(f'"{email}"')

    if website:
        queries.append(website)

    if keywords:
        queries.append(keywords)

    # Телефон не используется для поиска частных лиц.
    return queries[:5]


def investigate(fields):
    """Исследование общедоступных цифровых следов."""
    results = []
    seen_urls = set()

    queries = make_queries(fields)

    for query in queries:
        found = search_public_web(
            query,
            limit=MAX_RESULTS,
        )

        for item in found:
            url = item.get("url", "").strip()

            if not url or url in seen_urls:
                continue

            seen_urls.add(url)

            results.append({
                "title": item.get("title", "Без названия"),
                "url": url,
                "snippet": item.get("snippet", ""),
                "matched_query": query,
            })

            if len(results) >= MAX_RESULTS:
                break

        if len(results) >= MAX_RESULTS:
            break

    checks = {}

    email = fields.get("email", "").strip()
    website = fields.get("website", "").strip()

    if email:
        checks["email"] = validate_email(email)

    if website:
        checks["website"] = domain_check(website)

    return {
        "results": results,
        "checks": checks,
    }


def confidence_note(results):
    """Осторожная оценка полноты найденных материалов."""
    count = len(results)

    if count == 0:
        return (
            "Публичные совпадения не найдены. "
            "Это не доказывает отсутствие цифрового следа."
        )

    if count < 3:
        return (
            "Найдено мало источников. "
            "Требуется дополнительная проверка."
        )

    if count < 6:
        return (
            "Найдено несколько источников. "
            "Каждое совпадение требует ручной проверки."
        )

    return (
        "Найдено несколько публичных страниц. "
        "Автоматическое подтверждение личности не выполняется."
    )
