
import sys
import json
import numpy as np
import tensorflow as tf
from pathlib import Path
from tensorflow.keras.utils import load_img, img_to_array

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "models" / "MobileNetV2_final.keras"
CLASS_PATH = PROJECT_DIR / "class_names.json"

TEST_DIR = Path("/mnt/c/Users/acer/Desktop/dance_processed/test")

# Load class names
with open(CLASS_PATH, "r") as f:
    class_names = json.load(f)

# Load MobileNetV2 preprocessing function
preprocess_input = tf.keras.applications.mobilenet_v2.preprocess_input

# Load trained model
print("Loading MobileNetV2 model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    custom_objects={
        "preprocess_input": preprocess_input
    },
    safe_mode=False,
    compile=False
)

print("Model loaded successfully!")

# Select image
if len(sys.argv) > 1:
    image_path = Path(sys.argv[1])
else:
    image_extensions = {".jpg", ".jpeg", ".png"}
    image_path = next(
        p for p in (TEST_DIR / class_names[0]).iterdir()
        if p.suffix.lower() in image_extensions
    )

if not image_path.exists():
    raise FileNotFoundError(f"Image not found: {image_path}")

# Load and prepare image
image = load_img(
    image_path,
    target_size=(224, 224)
)

image_array = img_to_array(image)
image_array = np.expand_dims(image_array, axis=0)

# Predict
predictions = model.predict(image_array, verbose=0)[0]

predicted_index = np.argmax(predictions)
predicted_class = class_names[predicted_index]
confidence = predictions[predicted_index] * 100

# Display results
print("\n" + "=" * 45)
print("INDIAN CLASSICAL DANCE CLASSIFICATION")
print("=" * 45)

print("Image:", image_path.name)
print("Predicted Dance Form:", predicted_class)
print(f"Confidence: {confidence:.2f}%")

print("\nAll Class Probabilities:")

for index in np.argsort(predictions)[::-1]:
    print(
        f"{class_names[index]}: "
        f"{predictions[index] * 100:.2f}%"
    )

print("\nPrediction completed!")
