import json
import numpy as np
import tensorflow as tf

from pathlib import Path
from PIL import Image
from io import BytesIO

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

# Project paths
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = "models/best_dance_model.keras"
CLASS_PATH = BASE_DIR / "class_names.json"

# Load class names
with open(CLASS_PATH, "r") as f:
    class_names = json.load(f)

# Clean display names
display_names = {
    "Bharatanatyam": "Bharatanatyam",
    "Kathak_HD_Clean": "Kathak",
    "Kathakali_final": "Kathakali",
    "Manipuri_HD_Clean": "Manipuri",
    "Mohiniattam": "Mohiniyattam",
    "Sattriya_HD_Clean": "Sattriya",
    "chauu": "Chhau",
    "kuchipudi": "Kuchipudi",
    "odissi_HD_Clean": "Odissi"
}

# Load preprocessing function
preprocess_input = tf.keras.applications.mobilenet_v2.preprocess_input
def preprocess_image(image):
    image = image.convert("RGB")

    h, w = image.size[1], image.size[0]

    scale = 224 / max(h, w)

    new_w = int(w * scale)
    new_h = int(h * scale)

    image = image.resize((new_w, new_h))

    canvas = np.zeros((224, 224, 3), dtype=np.uint8)

    x_offset = (224 - new_w) // 2
    y_offset = (224 - new_h) // 2

    canvas[
        y_offset:y_offset + new_h,
        x_offset:x_offset + new_w
    ] = np.array(image)

    return canvas

# Load trained model
model = tf.keras.models.load_model(
    MODEL_PATH,
    custom_objects={
        "preprocess_input": preprocess_input
    },
    safe_mode=False,
    compile=False
)

app = FastAPI(title="Indian Classical Dance Classifier")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Dance Classifier API is running"}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):

    image_bytes = await file.read()

    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image = image.resize((224, 224))

    image_array = np.array(image, dtype=np.float32)
    image_array = np.expand_dims(image_array, axis=0)

    predictions = model.predict(image_array, verbose=0)[0]

    predicted_index = int(np.argmax(predictions))

    return {
        "predicted_class": display_names[class_names[predicted_index]],

        "confidence": round(
            float(predictions[predicted_index]) * 100, 2
        ),

        "all_predictions": {
            display_names[class_names[i]]:
            round(float(predictions[i]) * 100, 2)
            for i in range(len(class_names))
        }
    }   
