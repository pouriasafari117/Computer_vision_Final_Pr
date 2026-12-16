# Segmentation ideas test - state 2

# 1. Load the second captured frame and the first frame used for skin training.
# 2. Apply the same grayscale and color ideas, with training taken from frame 1.
# 3. Save a labeled comparison image and metrics for both hands in frame 2.

import json

import cv2
import numpy as np

from step1_camera import resize_frame
from step2_threshold import histogram_stretch, make_binary

INPUT_PATH = "docs/state2_capture.png"
TRAIN_PATH = "docs/white_bg_capture.png"
COMPARE_PATH = "docs/segmentation_state2_compare.png"
METRICS_PATH = "docs/segmentation_state2_metrics.json"

WORK_W = 160
WORK_H = 120
PANEL_W = 480
PANEL_H = 360
TITLE_H = 42

# Approximate outlines in 160x120 coordinates, drawn by eye for scoring only.
RAISED_HAND = np.array([
    [42, 31], [46, 38], [50, 48], [56, 54], [54, 61], [44, 65],
    [34, 61], [30, 53], [34, 41], [38, 35],
], dtype=np.int32)

LOWER_HAND = np.array([
    [73, 85], [76, 91], [79, 100], [88, 105], [89, 111], [80, 115],
    [69, 113], [65, 103], [66, 94], [70, 89],
], dtype=np.int32)

FACE_SKIN_BOXES = [(48, 58, 68, 82), (58, 74, 60, 68), (58, 74, 84, 92)]
NON_SKIN_BOXES = {
    "wall": [(10, 35, 35, 60)],
    "shirt": [(98, 115, 40, 85)],
    "hair": [(30, 42, 55, 88)],
    "poster": [(10, 27, 93, 118)],
}


def filled(mask_shape, polygon):
    mask = np.zeros(mask_shape, dtype=np.uint8)
    cv2.fillPoly(mask, [polygon], 255)
    return mask


def sample_pixels(rgb, boxes):
    parts = []
    for y1, y2, x1, x2 in boxes:
        parts.append(rgb[y1:y2, x1:x2].reshape(-1, 3))
    return np.concatenate(parts, axis=0).astype(float)


def morph_clean(mask):
    cleaned = cv2.medianBlur(mask, 3)
    kernel = np.ones((3, 3), np.uint8)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel, iterations=2)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel, iterations=1)
    return cleaned


def keep_components(mask, min_area):
    count, labels, stats, _centroids = cv2.connectedComponentsWithStats(
        (mask > 0).astype(np.uint8), connectivity=8)
    kept = np.zeros_like(mask)
    for label_id in range(1, count):
        if stats[label_id, cv2.CC_STAT_AREA] >= min_area:
            kept[labels == label_id] = 255
    return kept


def largest_component(mask):
    count, labels, stats, _centroids = cv2.connectedComponentsWithStats(
        (mask > 0).astype(np.uint8), connectivity=8)
    if count <= 1:
        return np.zeros_like(mask)
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    result = np.zeros_like(mask)
    result[labels == largest] = 255
    return result


def best_component_iou(mask, truth):
    count, labels, stats, _centroids = cv2.connectedComponentsWithStats(
        (mask > 0).astype(np.uint8), connectivity=8)
    best = 0.0
    true_bin = truth > 0
    for label_id in range(1, count):
        comp = labels == label_id
        inter = int(np.logical_and(comp, true_bin).sum())
        union = int(np.logical_or(comp, true_bin).sum())
        if union:
            best = max(best, inter / union)
    return best


def mask_metrics(mask, truth_all, truth_raised, truth_lower):
    pred = mask > 0
    true_all = truth_all > 0
    tp = int(np.logical_and(pred, true_all).sum())
    fp = int(np.logical_and(pred, np.logical_not(true_all)).sum())
    fn = int(np.logical_and(np.logical_not(pred), true_all).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall_all = tp / (tp + fn) if tp + fn else 0.0
    recall_raised = float(np.logical_and(pred, truth_raised > 0).sum() / max(int((truth_raised > 0).sum()), 1))
    recall_lower = float(np.logical_and(pred, truth_lower > 0).sum() / max(int((truth_lower > 0).sum()), 1))
    return {
        "precision_vs_both_hands": round(float(precision), 3),
        "recall_both_hands": round(float(recall_all), 3),
        "recall_raised_hand": round(float(recall_raised), 3),
        "recall_lower_hand": round(float(recall_lower), 3),
        "foreground_pct": round(float(pred.mean() * 100), 1),
        "best_component_iou_vs_raised": round(float(best_component_iou(mask, truth_raised)), 3),
        "best_component_iou_vs_lower": round(float(best_component_iou(mask, truth_lower)), 3),
    }


def component_details(mask, limit=6):
    count, labels, stats, centroids = cv2.connectedComponentsWithStats(
        (mask > 0).astype(np.uint8), connectivity=8)
    order = sorted(range(1, count), key=lambda i: int(stats[i, cv2.CC_STAT_AREA]), reverse=True)
    details = []
    for label_id in order[:limit]:
        area = int(stats[label_id, cv2.CC_STAT_AREA])
        if area < 50:
            continue
        cx, cy = centroids[label_id]
        ys, xs = np.where(labels == label_id)
        dist2 = (xs - cx) ** 2 + (ys - cy) ** 2
        far_index = int(np.argmax(dist2))
        details.append({
            "area": area,
            "box_xywh": [int(v) for v in stats[label_id, :4]],
            "centroid_xy": [round(float(cx), 1), round(float(cy), 1)],
            "farthest_point_xy": [int(xs[far_index]), int(ys[far_index])],
            "topmost_xy": [int(xs[int(np.argmin(ys))]), int(ys.min())],
            "rightmost_xy": [int(xs.max()), int(ys[int(np.argmax(xs))])],
        })
    return details


def normalized_rgb(rgb):
    total = rgb.sum(axis=2, keepdims=True)
    return rgb / np.maximum(total, 1.0)


def hsi_from_rgb(rgb):
    r = rgb[:, :, 0].astype(float)
    g = rgb[:, :, 1].astype(float)
    b = rgb[:, :, 2].astype(float)
    total = r + g + b
    intensity = total / 3.0
    saturation = np.where(total > 0, 1.0 - 3.0 * np.minimum(np.minimum(r, g), b) / np.maximum(total, 1.0), 0.0)
    numerator = 0.5 * ((r - g) + (r - b))
    denominator = np.sqrt(np.maximum((r - g) ** 2 + (r - b) * (g - b), 1e-9))
    angle = np.degrees(np.arccos(np.clip(numerator / denominator, -1.0, 1.0)))
    hue = np.where(g >= b, angle, 360.0 - angle)
    return hue, saturation, intensity


def build_masks(small_bgr, train_rgb):
    gray = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2GRAY)
    stretched = histogram_stretch(gray)
    binary, threshold = make_binary(stretched)
    subject_white = 255 - binary
    gray_clean = morph_clean(subject_white)

    rgb = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2RGB).astype(float)
    nrgb = normalized_rgb(rgb)
    r_n, g_n, b_n = nrgb[:, :, 0], nrgb[:, :, 1], nrgb[:, :, 2]
    intensity = rgb.sum(axis=2) / 3.0

    norm_rule = (
        (r_n >= 0.37) & (r_n <= 0.56) &
        (g_n >= 0.22) & (g_n <= 0.40) &
        (b_n <= 0.34) &
        (rgb[:, :, 0] > rgb[:, :, 1]) &
        (intensity >= 25) & (intensity <= 210)
    )

    hue, saturation, hsi_intensity = hsi_from_rgb(rgb)
    hsi_rule = (
        (hue <= 50) &
        (saturation >= 0.20) & (saturation <= 0.90) &
        (hsi_intensity >= 25) & (hsi_intensity <= 210)
    )

    face_pixels = sample_pixels(train_rgb, FACE_SKIN_BOXES)
    face_nrgb = face_pixels / np.maximum(face_pixels.sum(axis=1, keepdims=True), 1.0)
    prototype_rg = np.median(face_nrgb[:, :2], axis=0)
    chroma_distance = np.sqrt((r_n - prototype_rg[0]) ** 2 + (g_n - prototype_rg[1]) ** 2)
    chroma_rule = (chroma_distance < 0.075) & (intensity >= 25) & (intensity <= 210)

    classes = {"skin": face_pixels}
    for name, boxes in NON_SKIN_BOXES.items():
        classes[name] = sample_pixels(train_rgb, boxes)
    pixels = rgb.reshape(-1, 3)
    class_names = list(classes.keys())
    distances = []
    log_posteriors = []
    for name in class_names:
        values = classes[name]
        mean = values.mean(axis=0)
        var = np.maximum(values.var(axis=0), 25.0)
        diff = pixels - mean
        distances.append(np.sqrt((diff ** 2).sum(axis=1)))
        log_posteriors.append(-0.5 * np.sum(np.log(2 * np.pi * var) + (diff ** 2) / var, axis=1))
    skin_index = class_names.index("skin")
    mindist_skin = (np.argmin(np.stack(distances, axis=0), axis=0) == skin_index).reshape(WORK_H, WORK_W)
    bayes_skin = (np.argmax(np.stack(log_posteriors, axis=0), axis=0) == skin_index).reshape(WORK_H, WORK_W)

    masks = {
        "gray_otsu_inverted": subject_white,
        "gray_morph_clean": gray_clean,
        "gray_largest_component": largest_component(gray_clean),
        "normrgb_rule": np.where(norm_rule, 255, 0).astype(np.uint8),
        "hsi_rule": np.where(hsi_rule, 255, 0).astype(np.uint8),
        "chroma_tight_frame1_trained": np.where(chroma_rule, 255, 0).astype(np.uint8),
        "mindistance_frame1_trained": np.where(mindist_skin, 255, 0).astype(np.uint8),
        "bayesian_frame1_trained": np.where(bayes_skin, 255, 0).astype(np.uint8),
    }
    masks["normrgb_clean_components"] = keep_components(morph_clean(masks["normrgb_rule"]), 80)
    masks["hsi_clean_components"] = keep_components(morph_clean(masks["hsi_rule"]), 80)
    masks["normrgb_largest_component"] = largest_component(masks["normrgb_clean_components"])
    return masks, int(threshold)


def panel_image(image, title, subtitle=""):
    if len(image.shape) == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    resized = cv2.resize(image, (PANEL_W, PANEL_H), interpolation=cv2.INTER_NEAREST)
    titled = np.ones((PANEL_H + TITLE_H, PANEL_W, 3), dtype=np.uint8) * 255
    titled[TITLE_H:, :] = resized
    cv2.putText(titled, title, (8, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 0, 0), 1)
    if subtitle:
        cv2.putText(titled, subtitle, (8, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (90, 90, 90), 1)
    return titled


def build_comparison(small_bgr, masks, truth_all, threshold):
    gray = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2GRAY)
    overlay = gray.copy()
    cv2.polylines(overlay, [RAISED_HAND, LOWER_HAND], True, 255, 1)

    cells = [
        panel_image(small_bgr, "State 2 original 160x120", "two thumbs-up, face/body visible"),
        panel_image(masks["gray_otsu_inverted"], "A Gray Otsu inverted", "T=" + str(threshold)),
        panel_image(masks["gray_largest_component"], "B Gray+morph+largest", "largest blob"),
        panel_image(masks["normrgb_rule"], "C Normalized RGB rule", "Sec 8.2.3 + 8.4"),
        panel_image(masks["hsi_rule"], "D HSI rule", "Sec 8.3.1 + 8.4"),
        panel_image(masks["chroma_tight_frame1_trained"], "E Chroma tight", "trained on frame 1 face"),
        panel_image(masks["mindistance_frame1_trained"], "F Min-distance RGB", "trained on frame 1"),
        panel_image(masks["bayesian_frame1_trained"], "G Bayesian RGB", "trained on frame 1"),
        panel_image(masks["normrgb_clean_components"], "H NormRGB clean comps", "morph + keep >=80px"),
        panel_image(masks["hsi_clean_components"], "I HSI clean comps", "morph + keep >=80px"),
        panel_image(masks["normrgb_largest_component"], "J NormRGB largest only", "which blob is largest?"),
        panel_image(overlay, "Manual outlines", "raised (left) + lower hand"),
    ]
    rows = []
    for start in range(0, len(cells), 3):
        rows.append(np.hstack(cells[start:start + 3]))
    return np.vstack(rows)


def main():
    full_bgr = cv2.imread(INPUT_PATH)
    train_bgr = cv2.imread(TRAIN_PATH)
    if full_bgr is None or train_bgr is None:
        raise RuntimeError("Input or training image not found.")
    train_rgb = cv2.cvtColor(resize_frame(train_bgr), cv2.COLOR_BGR2RGB).astype(float)

    small_bgr = resize_frame(full_bgr)
    masks, threshold = build_masks(small_bgr, train_rgb)

    truth_raised = filled((WORK_H, WORK_W), RAISED_HAND)
    truth_lower = filled((WORK_H, WORK_W), LOWER_HAND)
    truth_all = np.maximum(truth_raised, truth_lower)

    results = {"gray_otsu_threshold": threshold}
    for name, mask in masks.items():
        results[name] = mask_metrics(mask, truth_all, truth_raised, truth_lower)
    results["normrgb_clean_components_list"] = component_details(masks["normrgb_clean_components"])
    results["hsi_clean_components_list"] = component_details(masks["hsi_clean_components"])
    results["note"] = "State 2 is not hand-only: both thumbs-up hands, face/body, and a foreground arm are visible."

    comparison = build_comparison(small_bgr, masks, truth_all, threshold)
    cv2.imwrite(COMPARE_PATH, comparison)
    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print("Saved:", COMPARE_PATH)
    print("Saved:", METRICS_PATH)
    for name, values in results.items():
        if isinstance(values, dict) and "recall_both_hands" in values:
            print(name, values)
    print("NormRGB components:", results["normrgb_clean_components_list"])


main()
