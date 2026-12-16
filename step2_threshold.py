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
    # Same simple incremental method as in the course notebook (training.ipynb):
    # walk all 256 thresholds, move one gray level at a time from class 1 to
    # class 0, and keep the threshold with the largest between-class variance.
    histogram = np.bincount(gray.ravel(), minlength=256)
    total_pixels = gray.size

    total_sum = 0
    for level in range(256):
        total_sum += level * histogram[level]

    count0 = 0
    sum0 = 0
    best_score = -1
    best_threshold = 0

    for threshold in range(256):
        count0 += histogram[threshold]
        sum0 += threshold * histogram[threshold]

        count1 = total_pixels - count0
        sum1 = total_sum - sum0

        if count0 == 0 or count1 == 0:
            continue

        weight0 = count0 / total_pixels
        weight1 = count1 / total_pixels
        mean0 = sum0 / count0
        mean1 = sum1 / count1

        score = weight0 * weight1 * (mean0 - mean1) ** 2

        if score > best_score:
            best_score = score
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
