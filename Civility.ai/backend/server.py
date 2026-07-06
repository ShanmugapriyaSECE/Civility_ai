from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import os

from main_pipeline import full_pipeline
from image_api import moderate_image
from video_api import moderate_video

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def format_scores(raw_result, input_type="text"):
    if not raw_result:
        return {}
    if "cyberbullying" in raw_result: # text / audio pipeline output
        return {
            "cyberbullying": raw_result.get("cyberbullying", 0),
            "harassment": raw_result.get("harassment", 0),
            "threat": raw_result.get("threat", 0),
            "profanity": raw_result.get("profanity", 0),
            "spam": raw_result.get("spam", 0) * 100 if raw_result.get("spam", 0) <= 1 else raw_result.get("spam", 0),
            "selfHarm": raw_result.get("self_harm", 0) * 100 if raw_result.get("self_harm", 0) <= 1 else raw_result.get("self_harm", 0),
            "sexualContent": raw_result.get("sexual_content", 0) * 100 if raw_result.get("sexual_content", 0) <= 1 else raw_result.get("sexual_content", 0),
        }
    elif "scores" in raw_result: # Image / Video api output
        scores = raw_result["scores"]
        return {
            "cyberbullying": scores.get("cyberbullying", 0),
            "harassment": scores.get("harassment", 0),
            "threat": scores.get("threat", 0),
            "profanity": scores.get("profanity", 0),
            "spam": scores.get("spam", 0),
            "selfHarm": scores.get("self_harm", 0),
            "sexualContent": scores.get("adult_content", 0) or scores.get("sexual_content", 0),
        }
    return {}

@app.post("/api/moderate/text")
async def moderate_text(text: str = Form(...)):
    res = full_pipeline("text", text)
    scores = format_scores(res["result"], "text")
    return {"scores": scores, "processed_text": res.get("processed_text")}

@app.post("/api/moderate/audio")
async def moderate_audio(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    
    try:
        res = full_pipeline("audio", tmp_path)
        scores = format_scores(res["result"], "audio")
        return {"scores": scores, "processed_text": res.get("processed_text")}
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)

@app.post("/api/moderate/image")
async def api_moderate_image(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    if not ext: ext = ".png"
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    
    try:
        res = moderate_image(tmp_path)
        scores = format_scores(res, "image")
        return {"scores": scores, "explanation": res.get("explanation", "") if res else ""}
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)

@app.post("/api/moderate/video")
async def api_moderate_video(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    if not ext: ext = ".mp4"
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    
    try:
        res = moderate_video(tmp_path)
        res_data = res.get("result", {}) if res else {}
        scores = format_scores(res_data, "video")
        return {"scores": scores}
    finally:
        if os.path.exists(tmp_path): os.unlink(tmp_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
