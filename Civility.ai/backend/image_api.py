import requests
import base64
import json
import os
import re

def encode_image(image_path):
    safe_path = os.path.realpath(image_path)
    with open(safe_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def moderate_image(image_path):
    image_path = image_path.strip().strip('"').strip("'")
    image_base64 = encode_image(image_path)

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
      "explanation": "<brief explanation of what was detected in the image>"
    }
    """

    api_key = os.environ.get("OPENROUTER_API_KEY")

    print("\nAnalyzing image, please wait...")

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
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
                            "image_url": {"url": f"data:image/png;base64,{image_base64}"}
                        },
                        {"type": "text", "text": prompt}
                    ]
                }
            ]
        })
    )

    result = response.json()

    if "choices" not in result:
        print("\n--- API Error ---")
        print(result)
        return None

    raw_content = result["choices"][0]["message"]["content"]

    json_match = re.search(r'\{.*\}', raw_content, re.DOTALL)
    if not json_match:
        print("\n--- Could not parse response ---")
        print(raw_content)
        return None

    scores = json.loads(json_match.group())
    return get_verdict(scores)

def get_verdict(scores, frame_info=""):
    categories = ["cyberbullying", "spam", "adult_content", "profanity", "threat", "self_harm", "harassment"]

    # Thresholds:
    # Blocked      : any category > 50
    # Under Review : any category > 25
    # Good to post : all categories <= 25
    triggered_blocked = [c for c in categories if scores.get(c, 0) > 50]
    triggered_review  = [c for c in categories if 25 < scores.get(c, 0) <= 50]

    if triggered_blocked:
        verdict = "🚫 Your content is blocked"
        triggered = triggered_blocked
    elif triggered_review:
        verdict = "⚠️  Your content is under review"
        triggered = triggered_review
    else:
        verdict = "✅ Your content is good to post"
        triggered = []

    label = f"\n--- Moderation Scores {frame_info}---"
    print(label)
    for c in categories:
        print(f"  {c:<20}: {scores.get(c, 0)}%")
    if triggered:
        print(f"\n  Triggered categories : {', '.join(triggered)}")
    print(f"\n--- Verdict ---")
    print(f"  {verdict}")
    print(f"\n--- Explanation ---")
    print(f"  {scores.get('explanation', 'No explanation provided.')}")

    return {
        "scores": {c: scores.get(c, 0) for c in categories},
        "triggered": triggered,
        "verdict": verdict,
        "explanation": scores.get("explanation", "")
    }

if __name__ == "__main__":
    image_path = input("Enter image path: ")
    moderate_image(image_path)
