import json
import urllib.parse
import urllib.request
from flask import Flask, render_template, request, jsonify
from deep_translator import GoogleTranslator, MyMemoryTranslator

app = Flask(__name__)
_translation_cache = {}


def _google_gtx_translate(text: str, source: str, target: str) -> str:
    """Fallback translation using Google's gtx JSON endpoint."""
    query = urllib.parse.urlencode({
        "client": "gtx",
        "sl": source,
        "tl": target,
        "dt": "t",
        "q": text,
    })
    url = f"https://translate.googleapis.com/translate_a/single?{query}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    parts = [chunk[0] for chunk in payload[0] if chunk and chunk[0]]
    return "".join(parts)


def _translate_with_fallback(text: str, source: str, target: str) -> str:
    """Translate text using GoogleTranslator with automatic fallbacks on rate limits."""
    cache_key = (source, target, text)
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]

    errors = []

    try:
        result = GoogleTranslator(source=source, target=target).translate(text)
        if result:
            _translation_cache[cache_key] = result
            return result
    except Exception as exc:
        errors.append(str(exc))

    try:
        result = _google_gtx_translate(text, source, target)
        if result:
            _translation_cache[cache_key] = result
            return result
    except Exception as exc:
        errors.append(str(exc))

    try:
        mm_source = "en" if source == "auto" else source
        if mm_source != target:
            result = MyMemoryTranslator(source=mm_source, target=target).translate(text)
            if result:
                _translation_cache[cache_key] = result
                return result
    except Exception as exc:
        errors.append(str(exc))

    raise RuntimeError(" | ".join(errors) or "All translation providers failed.")


@app.route("/")
def index():
    """Render the main translation website."""
    return render_template("index.html")


@app.route("/translate", methods=["POST"])
def translate_text():
    """Translate user text from source language to target language."""
    data = request.get_json() or {}
    text = (data.get("text") or "").strip()
    source = data.get("source", "auto")
    target = data.get("target", "hi")

    if not text:
        return jsonify({"error": "Please enter text to translate."}), 400

    try:
        translated = _translate_with_fallback(text, source, target)
        return jsonify({"translated_text": translated})
    except Exception as e:
        return jsonify({"error": f"Translation failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
