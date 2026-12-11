
import cv2
import numpy as np

IMG_SIZE = 224


def preprocess_image(image_path):

    # Read image
    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")

    # Convert BGR to RGB
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Resize while preserving aspect ratio
    h, w = image.shape[:2]

    scale = IMG_SIZE / max(h, w)

    new_w = int(w * scale)
    new_h = int(h * scale)

    image = cv2.resize(image, (new_w, new_h))

    # Add padding
    canvas = np.zeros((IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)

    x_offset = (IMG_SIZE - new_w) // 2
    y_offset = (IMG_SIZE - new_h) // 2

    canvas[
        y_offset:y_offset + new_h,
        x_offset:x_offset + new_w
    ] = image

    return canvas
