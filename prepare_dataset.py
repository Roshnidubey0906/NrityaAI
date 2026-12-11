
import os
import random
import hashlib
import shutil
from pathlib import Path

from PIL import Image, ImageEnhance

# =====================================
# CONFIGURATION
# =====================================

SOURCE = Path(r"C:\Users\acer\Documents\Indian_Classical_Dance_AI\dataset")

OUTPUT = Path(r"C:\Users\acer\Desktop\dance_processed")

TARGET = 650
TRAIN_COUNT = 520
VAL_COUNT = 65
TEST_COUNT = 65

SEED = 42
random.seed(SEED)

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# =====================================
# DUPLICATE REMOVAL
# =====================================

def remove_duplicates(folder):

    seen = set()
    unique = []

    for path in folder.iterdir():

        if path.suffix.lower() not in EXTENSIONS:
            continue

        try:
            with open(path, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()

            if digest not in seen:
                seen.add(digest)
                unique.append(path)

        except Exception as e:
            print("Skipping:", path, e)

    return unique


# =====================================
# IMAGE AUGMENTATION
# =====================================

def augment_image(source, destination):

    img = Image.open(source).convert("RGB")

    # Small rotation
    img = img.rotate(
        random.uniform(-10, 10),
        fillcolor=(0, 0, 0)
    )

    # Brightness
    img = ImageEnhance.Brightness(img).enhance(
        random.uniform(0.90, 1.10)
    )

    # Contrast
    img = ImageEnhance.Contrast(img).enhance(
        random.uniform(0.90, 1.10)
    )

    # Colour variation
    img = ImageEnhance.Color(img).enhance(
        random.uniform(0.95, 1.05)
    )

    img.save(destination, quality=95)


# =====================================
# CREATE OUTPUT FOLDERS
# =====================================

if OUTPUT.exists():
    raise FileExistsError(
        f"{OUTPUT} already exists. Rename or remove it before running."
    )

for split in ["train", "validation", "test"]:
    (OUTPUT / split).mkdir(parents=True)


# =====================================
# PROCESS EACH DANCE FORM
# =====================================

for class_folder in sorted(SOURCE.iterdir()):

    if not class_folder.is_dir():
        continue

    class_name = class_folder.name

    print("\nProcessing:", class_name)

    images = remove_duplicates(class_folder)

    random.shuffle(images)

    print("Unique originals:", len(images))

    required = TRAIN_COUNT + VAL_COUNT + TEST_COUNT

    if len(images) < VAL_COUNT + TEST_COUNT:
        raise ValueError(
            f"{class_name} needs at least 130 unique originals."
        )

    # Select originals for this class
    selected = images[:min(len(images), TARGET)]

    # Split ORIGINAL images before augmentation
    train_originals = selected[:TRAIN_COUNT]
    val_originals = selected[TRAIN_COUNT:TRAIN_COUNT + VAL_COUNT]
    test_originals = selected[TRAIN_COUNT + VAL_COUNT:required]

    # If fewer than 650 originals, reserve validation/test
    # and use all remaining originals for training
    if len(selected) < TARGET:

        train_originals = selected[:-VAL_COUNT - TEST_COUNT]
        val_originals = selected[-VAL_COUNT - TEST_COUNT:-TEST_COUNT]
        test_originals = selected[-TEST_COUNT:]

    train_dir = OUTPUT / "train" / class_name
    val_dir = OUTPUT / "validation" / class_name
    test_dir = OUTPUT / "test" / class_name

    for directory in [train_dir, val_dir, test_dir]:
        directory.mkdir(parents=True, exist_ok=True)

    # Copy training originals
    for i, image in enumerate(train_originals):
        shutil.copy2(
            image,
            train_dir / f"original_{i}{image.suffix.lower()}"
        )

    # Copy validation originals
    for i, image in enumerate(val_originals):
        shutil.copy2(
            image,
            val_dir / f"original_{i}{image.suffix.lower()}"
        )

    # Copy test originals
    for i, image in enumerate(test_originals):
        shutil.copy2(
            image,
            test_dir / f"original_{i}{image.suffix.lower()}"
        )

    # =================================
    # AUGMENT ONLY TRAINING DATA
    # =================================

    current_count = len(train_originals)

    additional = TRAIN_COUNT - current_count

    for i in range(additional):

        source_image = random.choice(train_originals)

        destination = train_dir / f"augmented_{i}.jpg"

        augment_image(source_image, destination)

    print("Training:", len(list(train_dir.iterdir())))
    print("Validation:", len(list(val_dir.iterdir())))
    print("Testing:", len(list(test_dir.iterdir())))

print("\n================================")
print("DATASET PREPARATION COMPLETED!")
print("Output:", OUTPUT)
print("================================")
