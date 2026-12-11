import json
import os

_locales: dict[str, dict] = {}
_locales_dir = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "locales"
)


def _load_locales():
    """Load locale JSON files from the locales directory."""
    global _locales
    if not os.path.exists(_locales_dir):
        return
    for filename in os.listdir(_locales_dir):
        if filename.endswith(".json"):
            lang = filename[:-5]
            path = os.path.join(_locales_dir, filename)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    _locales[lang] = json.load(f)
            except Exception:
                pass


def get_text(key: str, lang: str = "en", **kwargs) -> str:
    """Get a translated text by key and language code."""
    if not _locales:
        _load_locales()
    text = _locales.get(lang, {}).get(key, _locales.get("en", {}).get(key, key))
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, ValueError, IndexError):
            pass
    return text


def t(key: str, lang: str = "en", **kwargs) -> str:
    """Shortcut alias for get_text."""
    return get_text(key, lang, **kwargs)


def get_localized(item: dict, field: str, lang: str = "ru") -> str:
    """
    Dict ichidagi ko'p tilli maydonni tanlangan tilga mos ravishda olish.
    Masalan: field='name' -> item['name_ru'] yoki item['name_en']
    """
    if not item:
        return ""
    val = item.get(f"{field}_{lang}")
    if val:
        return str(val)
    for fallback in ("ru", "en", "uz"):
        val = item.get(f"{field}_{fallback}")
        if val:
            return str(val)
    if item.get(field):
        return str(item[field])
    return ""
