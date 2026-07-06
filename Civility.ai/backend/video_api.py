import cv2
import base64
import requests
import json
import os
import re
import tempfile
from image_api import get_verdict

API_KEY = os.environ.get("OPENROUTER_API_KEY")
FRAME_INTERVAL_SEC = 5  # 1 frame every 5 seconds

def encode_frame_base64(frame):
    _, buffer = cv2.imencode(".png", frame)
    return base64.b64encode(buffer).decode("utf-8")

def analyze_frame(frame_base64, frame_label=""):
    prompt = """
    You are a content moderation AI. Analyze this image carefully and rate the following categories on a scale of 0 to 100 (as a percentage likelihood):

    1. cyberbullying   - Does the image contain bullying, mocking, targeting, or humiliating someone?
    2. spam            - Does the image contain spam, fake promotions, clickbait, or misleading content?
    3. adult_content   - Does the image contain nudity, sexual content, or adult material?
    4. profanity       - Does the image contain offensive language, slurs, or hate text?
    5. threat          - Does the image contain weapons, threatening gestures, or violent content?
    6. self_harm       - Does the image contain self-harm, suicide-related content, or dangerous behavior?
    7. harassment      - Does the image contain harassment, hate symbols, or targeted abuse?

    Respond ONLY in this exact JSON format, no extra text:
    {
      "cyberbullying": <0-100>,
      "spam": <0-100>,
      "adult_content": <0-100>,
      "profanity": <0-100>,
      "threat": <0-100>,
      "self_harm": <0-100>,
      "harassment": <0-100>,
      "explanation": "<brief explanation of what was detected>"
    }
    """

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        data=json.dumps({
            "model": "nvidia/nemotron-nano-12b-v2-vl:free",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{frame_base64}"}
                        },
                        {"type": "text", "text": prompt}
                    ]
                }
            ]
        })
    )

    result = response.json()
    if "choices" not in result:
        print(f"  API Error on {frame_label}: {result}")
        return None

    raw_content = result["choices"][0]["message"]["content"]
    json_match = re.search(r'\{.*\}', raw_content, re.DOTALL)
    if not json_match:
        print(f"  Could not parse response for {frame_label}")
        return None

    return json.loads(json_match.group())

def moderate_video(video_path):
    video_path = video_path.strip().strip('"').strip("'")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Could not open video file.")
        return None

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration_sec = int(total_frames / fps) if fps > 0 else 0
    frame_step = int(fps * FRAME_INTERVAL_SEC)

    print(f"\nVideo Info: {duration_sec}s duration, {fps:.1f} fps")
    print(f"Analyzing 1 frame every {FRAME_INTERVAL_SEC} seconds...\n")

    categories = ["cyberbullying", "spam", "adult_content", "profanity", "threat", "self_harm", "harassment"]
    all_results = []
    frame_index = 0

    while True:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        if not ret:
            break

        timestamp = int(frame_index / fps) if fps > 0 else 0
        frame_label = f"Frame at {timestamp}s"
        print(f"🔍 Analyzing {frame_label}...")

        frame_base64 = encode_frame_base64(frame)
        scores = analyze_frame(frame_base64, frame_label)

        if scores is None:
            frame_index += frame_step
            continue

        result = get_verdict(scores, frame_info=f"({frame_label}) ")
        all_results.append({"timestamp": timestamp, **result})

        # Immediately return if any category exceeds 50 (threat detected)
        if result["triggered"] and any(scores.get(c, 0) > 50 for c in categories):
            print(f"\n🚨 Harmful content detected at {timestamp}s — stopping analysis immediately.")
            cap.release()
            return {
                "status": "early_exit",
                "flagged_at": f"{timestamp}s",
                "result": result,
                "all_frames_analyzed": all_results
            }

        frame_index += frame_step

    cap.release()

    if not all_results:
        print("No frames could be analyzed.")
        return None

    # Aggregate: take max score per category across all frames
    final_scores = {c: max(r["scores"][c] for r in all_results) for c in categories}
    final_scores["explanation"] = all_results[-1]["explanation"]

    print("\n========== Final Video Moderation Result ==========")
    final_result = get_verdict(final_scores, frame_info="(Overall) ")

    return {
        "status": "completed",
        "frames_analyzed": len(all_results),
        "result": final_result,
        "all_frames_analyzed": all_results
    }

if __name__ == "__main__":
    video_path = input("Enter video path: ")
    moderate_video(video_path)
