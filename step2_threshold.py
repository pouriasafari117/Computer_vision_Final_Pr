# Step 2 - Light normalization and thresholding

# 1. Stretch the gray image so its darkest and brightest pixels use 0-255.
# 2. Find an Otsu threshold from the histogram, or use a fixed threshold.
# 3. Turn the stretched image into a black-and-white mask.

import numpy as np

THRESHOLD_MODE = "otsu"  # "otsu" or "fixed"
FIXED_THRESHOLD = 127
GAMMA = 1.0  # 1.0 means gamma is off
INVERT_MASK = False


def histogram_stretch(gray):
    low = gray.min()
    high = gray.max()

    if high == low:
        return gray.copy()

    stretched = (gray.astype(float) - low) * 255.0 / (high - low)
    return stretched.clip(0, 255).astype(np.uint8)


def gamma_correct(gray):
    if GAMMA == 1.0:
        return gray.copy()

    normalized = gray.astype(float) / 255.0
    corrected = (normalized ** GAMMA) * 255.0
    return corrected.clip(0, 255).astype(np.uint8)


def otsu_threshold(gray):
    histogram = np.bincount(gray.ravel(), minlength=256)
    total_pixels = gray.size
    total_sum = np.dot(np.arange(256), histogram)

    count_back = 0
    sum_back = 0
    best_variance = -1
    best_threshold = 0

    for threshold in range(256):
        count_back += histogram[threshold]
        sum_back += threshold * histogram[threshold]
        count_front = total_pixels - count_back

        if count_back == 0 or count_front == 0:
            continue

        mean_back = sum_back / count_back
        mean_front = (total_sum - sum_back) / count_front
        weight_back = count_back / total_pixels
        weight_front = count_front / total_pixels
        variance = weight_back * weight_front * (mean_back - mean_front) ** 2

        if variance > best_variance:
            best_variance = variance
            best_threshold = threshold

    return best_threshold


def make_binary(gray):
    if THRESHOLD_MODE == "otsu":
        threshold = otsu_threshold(gray)
    else:
        threshold = FIXED_THRESHOLD

    binary = np.where(gray > threshold, 255, 0).astype(np.uint8)

    if INVERT_MASK:
        binary = 255 - binary

    return binary, threshold
