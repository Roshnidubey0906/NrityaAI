
import gc
import json
import time
import shutil
import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# =====================================================
# 1. CONFIGURATION
# =====================================================

DATASET_DIR = Path("/mnt/c/Users/acer/Desktop/dance_processed")
PROJECT_DIR = Path("/mnt/c/Users/acer/Documents/Indian_Classical_Dance_AI")

MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"
OUTPUT_DIR = PROJECT_DIR / "outputs"

for folder in [MODEL_DIR, REPORT_DIR, OUTPUT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

IMG_SIZE = (224, 224)
BATCH_SIZE = 4
EPOCHS = 8
SEED = 42

BEST_MODEL_PATH = MODEL_DIR / "best_dance_model.keras"

# =====================================================
# 2. GPU CHECK
# =====================================================

print("TensorFlow:", tf.__version__)

gpus = tf.config.list_physical_devices("GPU")
print("Available GPUs:", gpus)

if not gpus:
    raise RuntimeError("GPU not detected!")

for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)

# =====================================================
# 3. LOAD DATASET
# =====================================================

train_dir = DATASET_DIR / "train"
val_dir = DATASET_DIR / "validation"
test_dir = DATASET_DIR / "test"

for folder in [train_dir, val_dir, test_dir]:
    if not folder.exists():
        raise FileNotFoundError(folder)

train_raw = tf.keras.utils.image_dataset_from_directory(
    train_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=True,
    seed=SEED
)

class_names = train_raw.class_names
num_classes = len(class_names)

val_raw = tf.keras.utils.image_dataset_from_directory(
    val_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    class_names=class_names,
    shuffle=False
)

test_raw = tf.keras.utils.image_dataset_from_directory(
    test_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    class_names=class_names,
    shuffle=False
)

if num_classes != 9:
    raise ValueError(f"Expected 9 classes, got {num_classes}")

with open(PROJECT_DIR / "class_names.json", "w") as f:
    json.dump(class_names, f, indent=4)

print("\nClasses:", class_names)
print("Training images:", len(train_raw.file_paths))
print("Validation images:", len(val_raw.file_paths))
print("Testing images:", len(test_raw.file_paths))

# =====================================================
# 4. MODEL CONFIGURATIONS
# =====================================================

MODEL_CONFIGS = {
    "MobileNetV2": {
        "builder": tf.keras.applications.MobileNetV2,
        "preprocess": tf.keras.applications.mobilenet_v2.preprocess_input
    },
    "ResNet50": {
        "builder": tf.keras.applications.ResNet50,
        "preprocess": tf.keras.applications.resnet50.preprocess_input
    },
    "EfficientNetB0": {
        "builder": tf.keras.applications.EfficientNetB0,
        "preprocess": None
    },
    "DenseNet121": {
        "builder": tf.keras.applications.DenseNet121,
        "preprocess": tf.keras.applications.densenet.preprocess_input
    },
    "VGG16": {
        "builder": tf.keras.applications.VGG16,
        "preprocess": tf.keras.applications.vgg16.preprocess_input
    }
}

# =====================================================
# 5. BUILD MODEL
# =====================================================

def build_model(model_name):

    config = MODEL_CONFIGS[model_name]

    base_model = config["builder"](
        input_shape=(224, 224, 3),
        include_top=False,
        weights="imagenet"
    )

    base_model.trainable = False

    inputs = tf.keras.Input(shape=(224, 224, 3))
    x = inputs

    if config["preprocess"] is not None:
        x = tf.keras.layers.Lambda(
            config["preprocess"],
            name="preprocessing"
        )(x)

    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(128, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.3)(x)

    outputs = tf.keras.layers.Dense(
        num_classes,
        activation="softmax",
        dtype="float32"
    )(x)

    model = tf.keras.Model(inputs, outputs)

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model

# =====================================================
# 6. EVALUATION FUNCTION
# =====================================================

def evaluate_model(model, dataset, model_name, prefix):

    y_true = np.concatenate([
        labels.numpy() for _, labels in dataset
    ])

    probabilities = model.predict(dataset, verbose=1)
    y_pred = np.argmax(probabilities, axis=1)

    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(
        y_true, y_pred, average="macro", zero_division=0
    )
    recall = recall_score(
        y_true, y_pred, average="macro", zero_division=0
    )
    f1 = f1_score(
        y_true, y_pred, average="macro", zero_division=0
    )

    report = classification_report(
        y_true,
        y_pred,
        labels=np.arange(num_classes),
        target_names=class_names,
        zero_division=0
    )

    with open(
        REPORT_DIR / f"{model_name}_{prefix}_report.txt", "w"
    ) as f:
        f.write(report)

    cm = confusion_matrix(
        y_true, y_pred, labels=np.arange(num_classes)
    )

    fig, ax = plt.subplots(figsize=(11, 9))

    ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=class_names
    ).plot(
        ax=ax,
        cmap="Blues",
        xticks_rotation=45,
        colorbar=False
    )

    plt.title(f"{model_name} {prefix} Confusion Matrix")
    plt.tight_layout()
    plt.savefig(
        OUTPUT_DIR / f"{model_name}_{prefix}_confusion_matrix.png",
        dpi=200
    )
    plt.close()

    return {
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1 Score": f1
    }

# =====================================================
# 7. TRAIN AND COMPARE
# =====================================================

results = []

for model_name in MODEL_CONFIGS:

    print("\n" + "=" * 60)
    print("TRAINING:", model_name)
    print("=" * 60)

    tf.keras.backend.clear_session()
    gc.collect()

    model = build_model(model_name)

    checkpoint_path = MODEL_DIR / f"{model_name}_new_best.keras"

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=checkpoint_path,
            monitor="val_loss",
            save_best_only=True,
            mode="min",
            verbose=1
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

    start_time = time.time()

    history = model.fit(
        train_raw,
        validation_data=val_raw,
        epochs=EPOCHS,
        callbacks=callbacks
    )

    training_time = (time.time() - start_time) / 60

    # Save training graphs
    plt.figure(figsize=(10, 5))
    plt.plot(history.history["accuracy"], label="Training Accuracy")
    plt.plot(history.history["val_accuracy"], label="Validation Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title(f"{model_name} Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{model_name}_accuracy.png", dpi=200)
    plt.close()

    plt.figure(figsize=(10, 5))
    plt.plot(history.history["loss"], label="Training Loss")
    plt.plot(history.history["val_loss"], label="Validation Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title(f"{model_name} Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{model_name}_loss.png", dpi=200)
    plt.close()

    del model
    tf.keras.backend.clear_session()
    gc.collect()

    best_model = tf.keras.models.load_model(
        checkpoint_path,
        custom_objects={
            "preprocess_input": MODEL_CONFIGS[model_name]["preprocess"]
        },
        safe_mode=False
    )

    # Compare using validation only
    metrics = evaluate_model(
        best_model, val_raw, model_name, "validation"
    )

    metrics["Training Time (minutes)"] = training_time
    results.append(metrics)

    print("\nValidation results:", metrics)

    del best_model
    tf.keras.backend.clear_session()
    gc.collect()

# =====================================================
# 8. SELECT BEST MODEL USING VALIDATION F1
# =====================================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1 Score", ascending=False
)

results_df.to_csv(
    REPORT_DIR / "validation_model_comparison.csv",
    index=False
)

print("\nVALIDATION MODEL COMPARISON")
print(results_df.to_string(index=False))

best_name = results_df.iloc[0]["Model"]
print("\nSelected model:", best_name)

# Copy selected checkpoint to a separate API model path
shutil.copy2(
    MODEL_DIR / f"{best_name}_new_best.keras",
    BEST_MODEL_PATH
)

# =====================================================
# 9. FINAL TEST EVALUATION — WINNER ONLY
# =====================================================

best_model = tf.keras.models.load_model(
    BEST_MODEL_PATH,
    custom_objects={
        "preprocess_input": MODEL_CONFIGS[best_name]["preprocess"]
    },
    safe_mode=False
)

final_metrics = evaluate_model(
    best_model, test_raw, best_name, "test"
)

print("\nFINAL TEST RESULTS")
for key, value in final_metrics.items():
    print(f"{key}: {value}")

with open(REPORT_DIR / "final_test_results.json", "w") as f:
    json.dump(final_metrics, f, indent=4)

print("\nSelected model saved at:", BEST_MODEL_PATH)
print("Reports saved at:", REPORT_DIR)
print("Graphs saved at:", OUTPUT_DIR)
print("\nALL EXPERIMENTS COMPLETED!")
