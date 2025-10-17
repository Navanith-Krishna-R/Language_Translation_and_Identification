from flask import Flask, render_template, request, jsonify
from langdetect import detect
from googletrans import Translator

app = Flask(__name__)

# Initialize Google Translator
translator = Translator()

# Language code mapping (optional)
# This helps display full names in results if needed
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

# Detect language using langdetect
def predict_language(text):
    try:
        lang_code = detect(text)
        return lang_code
    except Exception as e:
        return "unknown"

# Translate text using Google Translate
def translate_to_target_language(text, detected_language, target_language):
    try:
        translation = translator.translate(text, src=detected_language, dest=target_language)
        return translation.text
    except Exception as e:
        return f"Translation failed: {e}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect', methods=['POST'])
def detect_language():
    user_text = request.form['user_text']
    detected_code = predict_language(user_text)
    detected_language = lang_name_map.get(detected_code, detected_code)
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
