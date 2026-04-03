import json


def parse_bot_response(text: str) -> dict | None:
    """Парсит ответ Dify. Возвращает dict или None если это обычный текст."""
    clean = text.strip()
    if clean.startswith("```json"):
        clean = clean[7:]
    if clean.startswith("```"):
        clean = clean[3:]
    if clean.endswith("```"):
        clean = clean[:-3]

    try:
        data = json.loads(clean.strip())
        if isinstance(data, dict) and "message" in data:
            if any(k in data for k in ("buttons", "products", "url_button")):
                return data
    except json.JSONDecodeError:
        pass

    return None
