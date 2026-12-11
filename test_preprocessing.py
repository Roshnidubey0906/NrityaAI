
from src.preprocessing import preprocess_image

import matplotlib.pyplot as plt
from PIL import Image

# Give the path of any test image on your laptop
image_path = "C:/Users/acer/Downloads/Kathak_image.jpg"

# Original image
original = Image.open(image_path)

# Process image
processed = preprocess_image(image_path)

print("Original dimensions:", original.size)
print("Processed dimensions:", processed.shape)

# Display both images
plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.imshow(original)
plt.title("Original Image")
plt.axis("off")

plt.subplot(1, 2, 2)
plt.imshow(processed)
plt.title("Preprocessed Image")
plt.axis("off")

plt.tight_layout()
plt.show()