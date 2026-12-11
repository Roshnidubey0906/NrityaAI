
import os
import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# ==========================================
# 1. CONFIGURATION
# ==========================================

DATASET_DIR = Path(
    "/mnt/c/Users/acer/Desktop/dance_processed"
)

PROJECT_DIR = Path(
    "/mnt/c/Users/acer/Documents/Indian_Classical_Dance_AI"
)

MODEL_DIR = PROJECT_DIR / "models"
OUTPUT_DIR = PROJECT_DIR / "outputs"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMG_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS_HEAD = 8
EPOCHS_FINE = 5
SEED = 42

# ==========================================
# 2. GPU CHECK
# ==========================================

print("\nTensorFlow Version:", tf.__version__)

gpus = tf.config.list_physical_devices("GPU")
print("Available GPUs:", gpus)

if not gpus:
    raise RuntimeError(
        "GPU not detected! Check TensorFlow GPU setup."
    )

for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)

print("\nGPU detected successfully!")

# ==========================================
# 3. LOAD DATASET
# ==========================================

train_dir = DATASET_DIR / "train"
val_dir = DATASET_DIR / "validation"
test_dir = DATASET_DIR / "test"

train_ds = tf.keras.utils.image_dataset_from_directory(
    train_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=True,
    seed=SEED
)

class_names = train_ds.class_names
NUM_CLASSES = len(class_names)

val_ds = tf.keras.utils.image_dataset_from_directory(
    val_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    class_names=class_names,
    shuffle=False
)

test_ds = tf.keras.utils.image_dataset_from_directory(
    test_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    class_names=class_names,
    shuffle=False
)

print("\nDance Forms:", class_names)
print("Number of classes:", NUM_CLASSES)

assert NUM_CLASSES == 9, "Expected exactly 9 dance classes."

# ==========================================
# 4. DATA PREPROCESSING
# ==========================================

AUTOTUNE = tf.data.AUTOTUNE

def preprocess_images(images, labels):
    images = tf.keras.applications.mobilenet_v2.preprocess_input(
        images
    )
    return images, labels

train_ds = train_ds.map(
    preprocess_images,
    num_parallel_calls=AUTOTUNE
).prefetch(AUTOTUNE)

val_ds = val_ds.map(
    preprocess_images,
    num_parallel_calls=AUTOTUNE
).prefetch(AUTOTUNE)

test_ds = test_ds.map(
    preprocess_images,
    num_parallel_calls=AUTOTUNE
).prefetch(AUTOTUNE)

# ==========================================
# 5. LOAD PRETRAINED MOBILENETV2
# ==========================================

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

# Freeze pretrained layers initially
base_model.trainable = False

# ==========================================
# 6. BUILD CLASSIFICATION MODEL
# ==========================================

inputs = tf.keras.Input(shape=(224, 224, 3))

x = base_model(inputs, training=False)

x = tf.keras.layers.GlobalAveragePooling2D()(x)

x = tf.keras.layers.Dense(
    128,
    activation="relu"
)(x)

x = tf.keras.layers.Dropout(0.3)(x)

outputs = tf.keras.layers.Dense(
    NUM_CLASSES,
    activation="softmax"
)(x)

model = tf.keras.Model(inputs, outputs)

model.summary()

# ==========================================
# 7. COMPILE MODEL
# ==========================================

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# ==========================================
# 8. CALLBACKS
# ==========================================

callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        MODEL_DIR / "best_dance_model.keras",
        monitor="val_accuracy",
        save_best_only=True,
        mode="max"
    ),

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    ),

    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=1e-7
    )
]

# ==========================================
# 9. TRAIN CLASSIFICATION HEAD
# ==========================================

print("\n========== STAGE 1: FEATURE EXTRACTION ==========\n")

history1 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS_HEAD,
    callbacks=callbacks
)

# ==========================================
# 10. FINE-TUNING
# ==========================================

print("\n========== STAGE 2: FINE-TUNING ==========\n")

base_model.trainable = True

# Keep most pretrained layers frozen
for layer in base_model.layers[:-20]:
    layer.trainable = False

# Keep Batch Normalization layers frozen
for layer in base_model.layers:
    if isinstance(layer, tf.keras.layers.BatchNormalization):
        layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.00001
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

history2 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS_FINE,
    callbacks=callbacks
)

# ==========================================
# 11. LOAD BEST MODEL
# ==========================================

best_model = tf.keras.models.load_model(
    MODEL_DIR / "best_dance_model.keras"
)

# ==========================================
# 12. TEST EVALUATION
# ==========================================

print("\n========== TEST EVALUATION ==========\n")

test_loss, test_accuracy = best_model.evaluate(test_ds)

print("Test Loss:", test_loss)
print("Test Accuracy:", test_accuracy)

# ==========================================
# 13. PREDICTIONS
# ==========================================

y_true = np.concatenate([
    labels.numpy()
    for _, labels in test_ds
])

predictions = best_model.predict(test_ds)

y_pred = np.argmax(predictions, axis=1)

# ==========================================
# 14. CLASSIFICATION REPORT
# ==========================================

report = classification_report(
    y_true,
    y_pred,
    target_names=class_names,
    zero_division=0
)

print("\nClassification Report:\n")
print(report)

with open(OUTPUT_DIR / "classification_report.txt", "w") as f:
    f.write(report)

# ==========================================
# 15. CONFUSION MATRIX
# ==========================================

cm = confusion_matrix(y_true, y_pred)

disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=class_names
)

fig, ax = plt.subplots(figsize=(12, 10))
disp.plot(
    ax=ax,
    cmap="Blues",
    xticks_rotation=45,
    colorbar=False
)

plt.title("Indian Classical Dance Classification")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "confusion_matrix.png",
    dpi=300
)

plt.close()

# ==========================================
# 16. TRAINING GRAPHS
# ==========================================

acc = history1.history["accuracy"] + history2.history["accuracy"]
val_acc = history1.history["val_accuracy"] + history2.history["val_accuracy"]

loss = history1.history["loss"] + history2.history["loss"]
val_loss = history1.history["val_loss"] + history2.history["val_loss"]

plt.figure(figsize=(10, 5))
plt.plot(acc, label="Training Accuracy")
plt.plot(val_acc, label="Validation Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.title("Model Accuracy")
plt.legend()
plt.savefig(OUTPUT_DIR / "accuracy_graph.png", dpi=300)
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(loss, label="Training Loss")
plt.plot(val_loss, label="Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.title("Model Loss")
plt.legend()
plt.savefig(OUTPUT_DIR / "loss_graph.png", dpi=300)
plt.close()

# ==========================================
# 17. SAVE FINAL MODEL AND CLASS NAMES
# ==========================================

best_model.save(
    MODEL_DIR / "indian_dance_classifier.keras"
)

with open(MODEL_DIR / "class_names.json", "w") as f:
    json.dump(class_names, f, indent=4)

print("\n===================================")
print("MODEL TRAINING COMPLETED!")
print("Test Accuracy:", test_accuracy)
print("Saved Model:", MODEL_DIR)
print("Reports:", OUTPUT_DIR)
print("===================================")
