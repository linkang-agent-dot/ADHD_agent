import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def load_rgba(path: Path) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise FileNotFoundError(path)
    if image.ndim != 3 or image.shape[2] != 4:
        raise ValueError(f"source must be RGBA/BGRA, got {image.shape}")
    return image


def load_bgr(path: Path) -> np.ndarray:
    image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(path)
    return image


def write_png(path: Path, image: np.ndarray) -> None:
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise RuntimeError(f"failed to encode {path}")
    encoded.tofile(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--banana", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--proof", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    source = load_rgba(args.source)
    banana = load_bgr(args.banana)

    sh, sw = source.shape[:2]
    th, tw = banana.shape[:2]
    source_rgb = source[:, :, :3]
    source_alpha = source[:, :, 3]

    # Register only on the architectural body; the water ring is intentionally excluded.
    feature_mask = np.where(source_alpha > 180, 255, 0).astype(np.uint8)
    feature_mask[int(sh * 0.90) :, :] = 0
    gray_source = cv2.cvtColor(source_rgb, cv2.COLOR_BGR2GRAY)
    gray_banana = cv2.cvtColor(banana, cv2.COLOR_BGR2GRAY)

    sift = cv2.SIFT_create(nfeatures=8000, contrastThreshold=0.02)
    kp1, des1 = sift.detectAndCompute(gray_source, feature_mask)
    kp2, des2 = sift.detectAndCompute(gray_banana, None)
    if des1 is None or des2 is None:
        raise RuntimeError("SIFT found no descriptors")

    matcher = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=100))
    pairs = matcher.knnMatch(des1, des2, k=2)
    good = [m for m, n in pairs if m.distance < 0.70 * n.distance]
    if len(good) < 12:
        raise RuntimeError(f"too few stable matches: {len(good)}")

    src_pts = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst_pts = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    matrix, inliers = cv2.estimateAffinePartial2D(
        src_pts,
        dst_pts,
        method=cv2.RANSAC,
        ransacReprojThreshold=6.0,
        maxIters=10000,
        confidence=0.999,
        refineIters=50,
    )
    if matrix is None or inliers is None:
        raise RuntimeError("affine registration failed")

    inlier_mask = inliers.ravel().astype(bool)
    inlier_count = int(inlier_mask.sum())
    projected = cv2.transform(src_pts[inlier_mask], matrix)
    rmse = float(np.sqrt(np.mean((projected - dst_pts[inlier_mask]) ** 2)))
    scale = float(np.hypot(matrix[0, 0], matrix[0, 1]))
    rotation_deg = float(np.degrees(np.arctan2(matrix[1, 0], matrix[0, 0])))

    # Architectural authority mask: retain the original city and blue-gold tray,
    # but exclude the broad exterior water ring. Coordinates are normalized from
    # the approved 1254-square master and intentionally leave Banana's water below.
    polygon = np.array(
        [
            [0.47, 0.00], [0.67, 0.04], [0.71, 0.20], [0.84, 0.35],
            [0.84, 0.49], [0.91, 0.58], [0.90, 0.76], [0.85, 0.83],
            [0.75, 0.87], [0.63, 0.89], [0.50, 0.91], [0.36, 0.89],
            [0.24, 0.86], [0.14, 0.80], [0.11, 0.68], [0.13, 0.57],
            [0.20, 0.51], [0.23, 0.36], [0.34, 0.28], [0.36, 0.14],
        ],
        dtype=np.float32,
    )
    polygon[:, 0] *= sw
    polygon[:, 1] *= sh
    authority = np.zeros((sh, sw), dtype=np.uint8)
    cv2.fillPoly(authority, [np.round(polygon).astype(np.int32)], 255)
    authority = cv2.GaussianBlur(authority, (0, 0), sigmaX=1.2, sigmaY=1.2)
    overlay_alpha = cv2.multiply(source_alpha, authority, scale=1.0 / 255.0)

    warped_rgb = cv2.warpAffine(
        source_rgb,
        matrix,
        (tw, th),
        flags=cv2.INTER_LANCZOS4,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0),
    )
    warped_alpha = cv2.warpAffine(
        overlay_alpha,
        matrix,
        (tw, th),
        flags=cv2.INTER_LANCZOS4,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )

    alpha_f = np.clip(warped_alpha.astype(np.float32) / 255.0, 0.0, 1.0)[:, :, None]
    composite = np.clip(
        warped_rgb.astype(np.float32) * alpha_f + banana.astype(np.float32) * (1.0 - alpha_f),
        0,
        255,
    ).astype(np.uint8)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.proof.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    write_png(args.out, composite)

    proof = np.concatenate([banana, composite], axis=1)
    write_png(args.proof, proof)

    report = {
        "source": str(args.source),
        "banana": str(args.banana),
        "output": str(args.out),
        "source_size": [sw, sh],
        "target_size": [tw, th],
        "good_matches": len(good),
        "inliers": inlier_count,
        "inlier_ratio": round(inlier_count / len(good), 4),
        "reprojection_rmse_px": round(rmse, 4),
        "scale": round(scale, 6),
        "rotation_deg": round(rotation_deg, 6),
        "matrix": matrix.tolist(),
        "overlay_alpha_nonzero_pct": round(float(np.mean(warped_alpha > 0) * 100.0), 3),
        "method": "SIFT + RANSAC affine registration; original RGB/alpha authority overlay; broad water excluded by architectural polygon",
    }
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
