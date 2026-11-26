import time
import logging
from django.conf import settings
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

LANG_NAMES = {
    "en": "English",
    "ru": "Russian",
    "uz": "Uzbek (Latin script)",
}


def _get_client():
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def safe_translate(text, src, dest, retries=3, delay=3):
    if not text or not text.strip():
        return text

    src_name = LANG_NAMES.get(src, src)
    dest_name = LANG_NAMES.get(dest, dest)
    prompt = (
        f"Translate the following text from {src_name} to {dest_name}. "
        "Keep solar/technical terminology accurate. "
        "Return ONLY the translated text without quotes, markdown wrappers, or explanations:\n\n"
        f"{text}"
    )

    client = _get_client()
    last_exc = None

    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.1),
            )
            result = (response.text or "").strip()
            if result:
                return result
        except Exception as e:
            last_exc = e
            logger.warning(
                "translate attempt %s/%s failed (%s -> %s): %r",
                attempt + 1, retries, src, dest, e,
            )
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))

    logger.error(
        "translate failed after %s retries (%s -> %s): %r",
        retries, src, dest, last_exc,
    )
    return None


def translate_html(html_content, src, dest, retries=3, delay=3):
    if not html_content or not html_content.strip():
        return html_content

    src_name = LANG_NAMES.get(src, src)
    dest_name = LANG_NAMES.get(dest, dest)
    prompt = (
        f"Translate the visible text inside this HTML fragment from {src_name} to {dest_name}. "
        "Preserve all HTML tags, attributes, classes, and structure strictly unchanged. "
        "Return ONLY the resulting HTML without markdown code fences or explanations:\n\n"
        f"{html_content}"
    )

    client = _get_client()
    last_exc = None

    for attempt in range(retries):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.1),
            )
            result = (response.text or "").strip()
            if result:
                return result
        except Exception as e:
            last_exc = e
            logger.warning(
                "translate_html attempt %s/%s failed (%s -> %s): %r",
                attempt + 1, retries, src, dest, e,
            )
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))

    logger.error(
        "translate_html failed after %s retries (%s -> %s): %r",
        retries, src, dest, last_exc,
    )
    return None
