from text_pipeline import process_text
from translate import translate_to_english
from speech_to_text import audio_to_text

def full_pipeline(input_type, data):

    # 🎤 Step 1: Convert audio → text
    if input_type == "audio":
        text = audio_to_text(data)
    else:
        text = data

    # 🌍 Step 2: Translate
    text = translate_to_english(text)

    # 🤖 Step 3: Model + Rules
    result = process_text(text)

    return {
        "processed_text": text,
        "result": result
    }