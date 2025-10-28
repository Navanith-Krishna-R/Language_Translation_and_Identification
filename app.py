from flask import Flask, render_template, request, jsonify
from langdetect import detect, detect_langs, DetectorFactory
from deep_translator import GoogleTranslator

app = Flask(__name__)

# Fix randomness in langdetect
DetectorFactory.seed = 0

# Supported language mapping
lang_name_map = {
    'en': 'English',
    'de': 'German',
    'fr': 'French',
    'es': 'Spanish',
    'hi': 'Hindi',
    'ta': 'Tamil',
    'te': 'Telugu',
    'kn': 'Kannada',
    'ml': 'Malayalam',
    'zh-cn': 'Chinese',
    'ja': 'Japanese',
    'ko': 'Korean'
}

supported_langs = set(lang_name_map.keys())


# ✅ Improved language detection function
def predict_language(text):
    try:
        text = text.strip()
        if not text:
            return 'en'

        # Try multi-probability detection
        detections = detect_langs(text)
        top_lang = detections[0].lang.lower()

        # Normalize Chinese variants
        if top_lang in ['zh', 'zh-cn', 'zh-tw']:
            top_lang = 'zh-cn'

        # Fix for aliases or close matches
        alias_map = {
            'tl': 'en',   # Tagalog → English
            'id': 'en',   # Indonesian → English
            'cy': 'en',   # Welsh → English
            'fa': 'hi',   # Persian → Hindi
        }

        if top_lang in alias_map:
            top_lang = alias_map[top_lang]

        # If unsupported, check Unicode-based guess
        if top_lang not in supported_langs:
            # Basic Unicode script checks for Indian languages
            if any('\u0900' <= ch <= '\u097F' for ch in text):
                top_lang = 'hi'   # Hindi
            elif any('\u0B80' <= ch <= '\u0BFF' for ch in text):
                top_lang = 'ta'   # Tamil
            elif any('\u0C00' <= ch <= '\u0C7F' for ch in text):
                top_lang = 'te'   # Telugu
            elif any('\u0C80' <= ch <= '\u0CFF' for ch in text):
                top_lang = 'kn'   # Kannada
            elif any('\u0D00' <= ch <= '\u0D7F' for ch in text):
                top_lang = 'ml'   # Malayalam
            elif any('\u4E00' <= ch <= '\u9FFF' for ch in text):
                top_lang = 'zh-cn'  # Chinese
            elif any('\u3040' <= ch <= '\u309F' for ch in text):
                top_lang = 'ja'   # Japanese
            elif any('\uAC00' <= ch <= '\uD7AF' for ch in text):
                top_lang = 'ko'   # Korean
            else:
                top_lang = 'en'

        return top_lang

    except Exception:
        # Unicode fallback for short text
        if any('\u0900' <= ch <= '\u097F' for ch in text):
            return 'hi'
        return 'en'


# ✅ Translation function
def translate_to_target_language(text, detected_language, target_language):
    try:
        translated = GoogleTranslator(source=detected_language, target=target_language).translate(text)
        return translated
    except Exception as e:
        return f"Translation failed: {e}"


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/detect', methods=['POST'])
def detect_language():
    user_text = request.form['user_text']
    detected_code = predict_language(user_text)
    detected_language = lang_name_map.get(detected_code, 'English')
    return jsonify({'detected_language': detected_language, 'language_code': detected_code})


@app.route('/translate', methods=['POST'])
def translate():
    user_text = request.form['user_text']
    detected_code = request.form['detected_language']
    target_language = request.form['target_language']
    translated_text = translate_to_target_language(user_text, detected_code, target_language)
    return jsonify({'translated_text': translated_text})


if __name__ == '__main__':
    app.run(debug=True)
