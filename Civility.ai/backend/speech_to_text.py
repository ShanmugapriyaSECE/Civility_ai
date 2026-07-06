import whisper

model = whisper.load_model("base")  # CPU-friendly

def audio_to_text(audio_path):
    result = model.transcribe(audio_path)
    return result["text"]