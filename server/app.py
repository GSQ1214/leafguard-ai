from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
import torch
from transformers import AutoImageProcessor, AutoModelForImageClassification

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_ID = "wambugu71/crop_leaf_diseases_vit"
processor = AutoImageProcessor.from_pretrained(MODEL_ID)
model = AutoModelForImageClassification.from_pretrained(MODEL_ID)
model.eval()

def map_to_frontend_key(raw_label: str) -> str:
    s = raw_label.lower()
    if "healthy" in s:
        return "healthy"
    if "rust" in s:
        return "rust"
    if "blight" in s:
        return "blight"
    if "spot" in s or "blast" in s:
        return "spot"
    if "mildew" in s or "powdery" in s:
        return "powdery"
    return "anthracnose"

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    img = Image.open(io.BytesIO(await file.read())).convert("RGB")
    inputs = processor(images=img, return_tensors="pt")
    with torch.no_grad():
        probs = torch.softmax(model(**inputs).logits, dim=1)[0]

    top_vals, top_idxs = torch.topk(probs, k=min(3, len(probs)))
    scores = [
        {
            "label": model.config.id2label[int(idx)],
            "pct": round(float(val) * 100, 1),
        }
        for val, idx in zip(top_vals, top_idxs)
    ]
    top_raw = model.config.id2label[int(top_idxs[0])]
    return {"key": map_to_frontend_key(top_raw), "raw_label": top_raw, "scores": scores}