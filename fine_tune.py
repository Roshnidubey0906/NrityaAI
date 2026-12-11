
import os
import json
import numpy as np
import tensorflow as tf

from sklearn.metrics import f1_score, classification_report
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ReduceLROnPlateau,
    ModelCheckpoint
)

# -----------------------------
# 1. CONFIGURATION
# -----------------------------

DATA_DIR = "/mnt/c/Users/acer/Desktop/dance_processed"
MODEL_PATH = "models/best_dance_model.keras"

IMG_SIZE = (224, 224)
BATCH_SIZE = 4
EPOCHS = 15
LEARNING_RATE = 0.00001

# -----------------------------
# 2. LOAD DATA
# -----------------------------

with open("class_names.json", "r") as f:
    class_names = json.load(f)

train_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATA_DIR, "train"),
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_names=class_names,
    shuffle=True,
    seed=42
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATA_DIR, "validation"),
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_names=class_names,
    shuffle=False
)

# -----------------------------
# 3. LOAD BEST MODEL
# -----------------------------

model = tf.keras.models.load_model(
    MODEL_PATH,
    custom_objects={
        "preprocess_input":
            tf.keras.applications.mobilenet_v2.preprocess_input
    },
    safe_mode=False
)

print("Original model loaded successfully")
model.summary()

# -----------------------------
# 4. FIND PRETRAINED BACKBONE
# -----------------------------

base_model = next(
    layer for layer in model.layers
    if isinstance(layer, tf.keras.Model)
)

# Freeze most layers
base_model.trainable = True

for layer in base_model.layers[:-30]:
    layer.trainable = False

# Keep Batch Normalization layers frozen
for layer in base_model.layers:
    if isinstance(layer, tf.keras.layers.BatchNormalization):
        layer.trainable = False

print("Backbone:", base_model.name)
print("Trainable layers:", sum(
    layer.trainable for layer in base_model.layers
))

# -----------------------------
# 5. DATA AUGMENTATION
# -----------------------------

augmentation = tf.keras.Sequential([
    layers.RandomRotation(0.03),
    layers.RandomZoom(0.08),
    layers.RandomContrast(0.10)
])
inputs = layers.Input(shape=(224, 224, 3))
x = augmentation(inputs)
outputs = model(x)

tuned_model = models.Model(inputs, outputs)

# -----------------------------
# 6. COMPILE
# -----------------------------

tuned_model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=LEARNING_RATE
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# -----------------------------
# 7. CALLBACKS
# -----------------------------

os.makedirs("models", exist_ok=True)

callbacks = [
    EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True
    ),

    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=1e-7
    ),

    ModelCheckpoint(
        "models/fine_tuned_candidate.keras",
        monitor="val_loss",
        save_best_only=True
    )
]

# -----------------------------
# 8. TRAIN
# -----------------------------

history = tuned_model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    callbacks=callbacks
)

# -----------------------------
# 9. VALIDATION F1
# -----------------------------

best_model = tf.keras.models.load_model(
    "models/fine_tuned_candidate.keras",
    custom_objects={
        "preprocess_input":
            tf.keras.applications.mobilenet_v2.preprocess_input
    },
    safe_mode=False
)

y_true = np.concatenate([
    labels.numpy() for _, labels in val_ds
])

y_pred = np.argmax(
    best_model.predict(val_ds),
    axis=1
)

f1 = f1_score(
    y_true,
    y_pred,
    average="macro"
)

print("\nFine-tuned validation F1:", f1)

print(classification_report(
    y_true,
    y_pred,
    target_names=class_names
))
