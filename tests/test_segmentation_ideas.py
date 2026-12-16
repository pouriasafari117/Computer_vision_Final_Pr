# Segmentation ideas test

# 1. Load the captured white-background photo at the working size 160x120.
# 2. Try grayscale, color, trained pixel-classification, and template ideas from the book.
# 3. Save a labeled comparison image and a small metrics table for the hand region.

import json

import cv2
import numpy as np

from step1_camera import resize_frame, to_gray
from step2_threshold import histogram_stretch, make_binary

INPUT_PATH = "docs/white_bg_capture.png"
COMPARE_PATH = "docs/segmentation_ideas_compare.png"
METRICS_PATH = "docs/segmentation_ideas_metrics.json"

WORK_W = 160
WORK_H = 120
PANEL_W = 480
PANEL_H = 360
TITLE_H = 42

# Approximate hand outline in the 160x120 working image, drawn by eye for scoring only.
HAND_POLYGON = np.array([
    [117, 51], [122, 59], [123, 71], [130, 79], [126, 90], [118, 91],
    [110, 85], [103, 80], [100, 71], [105, 65], [109, 58], [114, 54],
], dtype=np.int32)

# Training boxes in working coordinates: (y1, y2, x1, x2)
FACE_SKIN_BOXES = [(48, 58, 68, 82), (58, 74, 60, 68), (58, 74, 84, 92)]
NON_SKIN_BOXES = {
    "wall": [(10, 35, 35, 60)],
    "shirt": [(98, 115, 40, 85)],
    "hair": [(30, 42, 55, 88)],
    "poster": [(10, 27, 93, 118)],
}


def hand_ground_truth():
    mask = np.zeros((WORK_H, WORK_W), dtype=np.uint8)
    cv2.fillPoly(mask, [HAND_POLYGON], 255)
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


def component_scores(mask, truth):
    count, labels, stats, _centroids = cv2.connectedComponentsWithStats(
        (mask > 0).astype(np.uint8), connectivity=8)
    best_iou = 0.0
    best_area = 0
    best_box = []
    big_count = 0
    largest_area = 0
    largest_box = []
    truth_bin = truth > 0
    for label_id in range(1, count):
        area = int(stats[label_id, cv2.CC_STAT_AREA])
        if area >= 50:
            big_count += 1
        if area > largest_area:
            largest_area = area
            largest_box = [int(v) for v in stats[label_id, :4]]
        comp = labels == label_id
        inter = int(np.logical_and(comp, truth_bin).sum())
        union = int(np.logical_or(comp, truth_bin).sum())
        iou = inter / union if union else 0.0
        if iou > best_iou:
            best_iou = iou
            best_area = area
            best_box = [int(v) for v in stats[label_id, :4]]
    return best_iou, best_area, best_box, big_count, largest_area, largest_box


def mask_metrics(mask, truth):
    pred = mask > 0
    true = truth > 0
    tp = int(np.logical_and(pred, true).sum())
    fp = int(np.logical_and(pred, np.logical_not(true)).sum())
    fn = int(np.logical_and(np.logical_not(pred), true).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    iou = tp / (tp + fp + fn) if tp + fp + fn else 0.0
    best_iou, best_area, best_box, big_count, largest_area, largest_box = component_scores(mask, truth)
    return {
        "precision": round(float(precision), 3),
        "hand_recall": round(float(recall), 3),
        "iou_vs_hand": round(float(iou), 3),
        "foreground_pct": round(float(pred.mean() * 100), 1),
        "components_ge_50px": int(big_count),
        "best_component_iou": round(float(best_iou), 3),
        "best_component_area": int(best_area),
        "best_component_box_xywh": best_box,
        "largest_component_area": int(largest_area),
        "largest_component_box_xywh": largest_box,
    }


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


def gray_masks(gray):
    stretched = histogram_stretch(gray)
    binary, threshold = make_binary(stretched)
    subject_white = 255 - binary
    cleaned = morph_clean(subject_white)
    return {
        "gray_otsu_inverted": subject_white,
        "gray_morph_clean": cleaned,
        "gray_largest_component": largest_component(cleaned),
    }, int(threshold)


def color_masks(rgb):
    nrgb = normalized_rgb(rgb)
    r_n = nrgb[:, :, 0]
    g_n = nrgb[:, :, 1]
    b_n = nrgb[:, :, 2]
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

    face_pixels = sample_pixels(rgb, FACE_SKIN_BOXES)
    face_nrgb = face_pixels / np.maximum(face_pixels.sum(axis=1, keepdims=True), 1.0)
    prototype_rg = np.median(face_nrgb[:, :2], axis=0)
    chroma_distance = np.sqrt((r_n - prototype_rg[0]) ** 2 + (g_n - prototype_rg[1]) ** 2)
    chroma_rule = (chroma_distance < 0.10) & (intensity >= 25) & (intensity <= 210)

    masks = {
        "normrgb_rule": np.where(norm_rule, 255, 0).astype(np.uint8),
        "hsi_rule": np.where(hsi_rule, 255, 0).astype(np.uint8),
        "chroma_distance": np.where(chroma_rule, 255, 0).astype(np.uint8),
    }
    masks["chroma_tight_0075"] = np.where(
        (chroma_distance < 0.075) & (intensity >= 25) & (intensity <= 210), 255, 0).astype(np.uint8)
    masks["normrgb_strict_saturation"] = np.where(
        norm_rule & (saturation >= 0.26), 255, 0).astype(np.uint8)
    masks["hsi_clean_components"] = keep_components(morph_clean(masks["hsi_rule"]), 80)
    masks["normrgb_clean_components"] = keep_components(morph_clean(masks["normrgb_rule"]), 80)
    return masks


def trained_masks(rgb):
    classes = {"skin": sample_pixels(rgb, FACE_SKIN_BOXES)}
    for name, boxes in NON_SKIN_BOXES.items():
        classes[name] = sample_pixels(rgb, boxes)

    pixels = rgb.reshape(-1, 3).astype(float)
    means = {}
    variances = {}
    for name, values in classes.items():
        means[name] = values.mean(axis=0)
        variances[name] = np.maximum(values.var(axis=0), 25.0)

    distance_names = []
    distances = []
    log_posteriors = []
    for name in classes:
        diff = pixels - means[name]
        distances.append(np.sqrt((diff ** 2).sum(axis=1)))
        var = variances[name]
        log_pdf = -0.5 * np.sum(np.log(2 * np.pi * var) + (diff ** 2) / var, axis=1)
        log_posteriors.append(log_pdf)
        distance_names.append(name)

    dist_stack = np.stack(distances, axis=0)
    nearest = np.argmin(dist_stack, axis=0)
    mindist_skin = (nearest == distance_names.index("skin")).reshape(WORK_H, WORK_W)

    log_stack = np.stack(log_posteriors, axis=0)
    bayes_skin = (np.argmax(log_stack, axis=0) == distance_names.index("skin")).reshape(WORK_H, WORK_W)

    return {
        "mindistance_face_trained": np.where(mindist_skin, 255, 0).astype(np.uint8),
        "bayesian_face_trained": np.where(bayes_skin, 255, 0).astype(np.uint8),
    }


def template_panel(gray_work):
    x1, y1, x2, y2 = 100, 50, 131, 91
    template = gray_work[y1:y2, x1:x2]
    response = cv2.matchTemplate(gray_work, template, cv2.TM_CCOEFF_NORMED)
    _min_val, max_val, _min_loc, max_loc = cv2.minMaxLoc(response)
    heat = cv2.normalize(response, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    heat_color = cv2.applyColorMap(heat, cv2.COLORMAP_JET)
    found = cv2.cvtColor(gray_work, cv2.COLOR_GRAY2BGR).copy()
    cv2.rectangle(found, max_loc, (max_loc[0] + template.shape[1], max_loc[1] + template.shape[0]), (0, 0, 255), 1)
    return heat_color, found, float(max_val), max_loc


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


def build_comparison(small_bgr, masks, heat_color, found, truth, threshold, template_score):
    gray_truth = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2GRAY)
    truth_overlay = gray_truth.copy()
    cv2.polylines(truth_overlay, [HAND_POLYGON], True, 255, 1)

    cells = [
        panel_image(small_bgr, "Original 160x120", "thumb-up test frame"),
        panel_image(masks["gray_otsu_inverted"], "A Gray Otsu inverted", "T=" + str(threshold) + "  subject = white"),
        panel_image(masks["gray_largest_component"], "B Gray+morph+largest", "largest blob = whole person?"),
        panel_image(masks["normrgb_rule"], "C Normalized RGB rule", "Sec 8.2.3 + 8.4 color threshold"),
        panel_image(masks["hsi_rule"], "D HSI rule", "Sec 8.3.1 + 8.4, H<=50 S>=0.20"),
        panel_image(masks["chroma_distance"], "E Chroma distance", "Sec 8.4.1 + 9.2, face prototype"),
        panel_image(masks["mindistance_face_trained"], "F Min-distance RGB", "Sec 9.2, trained on face skin"),
        panel_image(masks["bayesian_face_trained"], "G Bayesian RGB", "Sec 9.3/9.4, trained on face skin"),
        panel_image(masks["hsi_clean_components"], "H HSI + morph + components", "Sec 5/6/7 cleanup, keep >=80px"),
        panel_image(heat_color, "I Template NCC heatmap", "Sec 5.2.1, score=" + format(template_score, ".2f")),
        panel_image(found, "J Template best match", "same hand crop, not a direction test"),
        panel_image(truth_overlay, "Manual hand outline", "approximate scoring region only"),
    ]

    rows = []
    for start in range(0, len(cells), 3):
        rows.append(np.hstack(cells[start:start + 3]))
    return np.vstack(rows)


def main():
    full_bgr = cv2.imread(INPUT_PATH)
    if full_bgr is None:
        raise RuntimeError("Input image not found: " + INPUT_PATH)

    # Keep the exact program resize path, but disable the mirror flip for this saved frame.
    small_bgr = resize_frame(full_bgr)
    gray = to_gray(small_bgr)
    rgb = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2RGB)

    masks = {}
    gray_result, threshold = gray_masks(gray)
    masks.update(gray_result)
    masks.update(color_masks(rgb))
    masks.update(trained_masks(rgb))

    heat_color, found, template_score, template_loc = template_panel(histogram_stretch(gray))
    truth = hand_ground_truth()

    results = {}
    for name, mask in masks.items():
        results[name] = mask_metrics(mask, truth)
    results["template_ncc"] = {
        "best_score": round(float(template_score), 3),
        "best_location_xy": [int(template_loc[0]), int(template_loc[1])],
        "note": "template cropped from the same frame",
    }
    results["gray_otsu_threshold"] = int(threshold)

    comparison = build_comparison(small_bgr, masks, heat_color, found, truth, threshold, template_score)
    cv2.imwrite(COMPARE_PATH, comparison)

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    print("Saved:", COMPARE_PATH)
    print("Saved:", METRICS_PATH)
    for name, values in results.items():
        if isinstance(values, dict) and "iou_vs_hand" in values:
            print(name, values)


main()
