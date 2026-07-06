import os
from image_api import moderate_image
from video_api import moderate_video
from text_pipeline import process_text
from translate import translate_to_english
from speech_to_text import audio_to_text

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
AUDIO_EXTENSIONS = {".wav", ".mp3", ".ogg", ".m4a", ".flac"}

CATEGORIES = ["cyberbullying", "spam", "adult_content", "profanity", "threat", "self_harm", "harassment"]

def get_verdict(scores):
    triggered_blocked = [c for c in CATEGORIES if scores.get(c, 0) > 50]
    triggered_review  = [c for c in CATEGORIES if 25 < scores.get(c, 0) <= 50]

    if triggered_blocked:
        return "🚫 Your content is blocked", triggered_blocked
    elif triggered_review:
        return "⚠️  Your content is under review", triggered_review
    else:
        return "✅ Your content is good to post", []

def normalize_text_scores(raw):
    # model_inference returns: cyberbullying, harassment, threat, profanity (0-100)
    # rule_engine returns: spam, self_harm, sexual_content (0 or 1)
    # Normalize rule_engine binary (0/1) → percentage (0 or 100)
    # Map sexual_content → adult_content to match unified categories
    return {
        "cyberbullying": raw.get("cyberbullying", 0),
        "spam":          raw.get("spam", 0) * 100,
        "adult_content": raw.get("sexual_content", 0) * 100,
        "profanity":     raw.get("profanity", 0),
        "threat":        raw.get("threat", 0),
        "self_harm":     raw.get("self_harm", 0) * 100,
        "harassment":    raw.get("harassment", 0),
    }

def run_text_pipeline(text):
    translated = translate_to_english(text)
    raw_scores = process_text(translated)
    scores = normalize_text_scores(raw_scores)
    verdict, triggered = get_verdict(scores)

    return {
        "scores": scores,
        "triggered": triggered,
        "verdict": verdict,
        "processed_text": translated,
        "explanation": f"Triggered categories: {', '.join(triggered)}" if triggered else "No harmful content detected."
    }

def run_audio_pipeline(file_path):
    print("\nTranscribing audio, please wait...")
    text = audio_to_text(file_path)
    print(f"  Transcribed text: {text}")
    return run_text_pipeline(text)

def print_result(result, input_type):
    print(f"\n{'='*52}")
    print(f"  Civility.ai — {input_type.upper()} Moderation Result")
    print(f"{'='*52}")

    scores = result.get("scores", {})
    if scores:
        print("\n  Moderation Scores:")
        for c in CATEGORIES:
            val = scores.get(c, 0)
            filled = int(val / 10)
            bar = "█" * filled + "░" * (10 - filled)
            print(f"  {c:<20}: [{bar}] {val}%")

    if result.get("triggered"):
        print(f"\n  ⚠ Triggered  : {', '.join(result['triggered'])}")

    print(f"\n  Verdict      : {result.get('verdict', 'N/A')}")

    if result.get("explanation"):
        print(f"\n  Explanation  : {result['explanation']}")

    if result.get("processed_text"):
        print(f"\n  Processed Text: {result['processed_text']}")

    if result.get("flagged_at"):
        print(f"\n  Flagged At   : {result['flagged_at']}")

    if result.get("frames_analyzed"):
        print(f"  Frames Analyzed: {result['frames_analyzed']}")

    print(f"{'='*52}\n")

def analyze(input_data):
    input_data = input_data.strip().strip('"').strip("'")

    if os.path.isfile(input_data):
        ext = os.path.splitext(input_data)[1].lower()

        if ext in IMAGE_EXTENSIONS:
            print(f"\n📷 Image detected → running image pipeline...")
            result = moderate_image(input_data)
            return result, "image"

        elif ext in VIDEO_EXTENSIONS:
            print(f"\n🎬 Video detected → running video pipeline...")
            video_result = moderate_video(input_data)
            if video_result:
                final = video_result.get("result", {})
                final["frames_analyzed"] = video_result.get("frames_analyzed")
                final["flagged_at"] = video_result.get("flagged_at")
                final["status"] = video_result.get("status")
                return final, "video"
            return None, None

        elif ext in AUDIO_EXTENSIONS:
            print(f"\n🎤 Audio detected → running audio pipeline...")
            result = run_audio_pipeline(input_data)
            return result, "audio"

        else:
            print(f"❌ Unsupported file type: {ext}")
            return None, None

    else:
        print(f"\n📝 Text detected → running text pipeline...")
        result = run_text_pipeline(input_data)
        return result, "text"

if __name__ == "__main__":
    print("\n🔹 Civility.ai — Unified Moderation Pipeline 🔹")
    print("  Supports : text, image (.png .jpg), video (.mp4 .avi), audio (.wav .mp3)")
    print("  Usage    : paste file path OR type text directly")
    print("  Type 'quit' to exit\n")

    while True:
        user_input = input("Enter input: ").strip()
        if user_input.lower() == "quit":
            print("Exiting...")
            break
        if not user_input:
            continue

        result, input_type = analyze(user_input)
        if result and input_type:
            print_result(result, input_type)
        else:
            print("❌ Could not process input.\n")
