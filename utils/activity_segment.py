"""
<<<<<<< HEAD
활동 구간(운동 프레임) 선별 유틸.
기본은 ML 추론, 실패 시 규칙 기반으로 폴백한다.
"""
from pathlib import Path

=======
모션 기반 분석 구간 선별 유틸.
"""
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
import cv2
import numpy as np


<<<<<<< HEAD
DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[1] / "data" / "models" / "activity_filter.pkl"


def _safe_imread(path, flags):
    # Windows 한글 경로에서 cv2.imread 실패를 피하기 위해 imdecode를 우선 사용한다.
    try:
        data = np.fromfile(str(path), dtype=np.uint8)
        if data.size > 0:
            img = cv2.imdecode(data, flags)
            if img is not None:
                return img
    except Exception:
        pass
    return cv2.imread(str(path), flags)


def _load_gray_small(img_path, size=(160, 90)):
    img = _safe_imread(img_path, cv2.IMREAD_GRAYSCALE)
=======
def _load_gray_small(img_path, size=(160, 90)):
    img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
    if img is None:
        return None
    small = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(small, (5, 5), 0)


<<<<<<< HEAD
def _fill_short_gaps(flags, max_gap):
    filled = flags[:]
    i = 0
    n = len(flags)
    while i < n:
        if flags[i]:
            i += 1
            continue
        start = i
        while i < n and not flags[i]:
            i += 1
        end = i - 1
        left_active = (start - 1) >= 0 and flags[start - 1]
        right_active = i < n and flags[i]
        if left_active and right_active and (end - start + 1) <= max_gap:
            for j in range(start, i):
                filled[j] = True
    return filled


def _flags_to_selected_indices(flags, extract_fps, padding_seconds, min_segment_seconds):
    if not flags:
        return set()

    min_seg = max(1, int(round(extract_fps * min_segment_seconds)))
    pad = max(1, int(round(extract_fps * padding_seconds)))

    segments = []
    in_seg = False
    seg_start = 0
    for idx, active in enumerate(flags):
        if active and not in_seg:
            seg_start = idx
            in_seg = True
        if not active and in_seg:
            segments.append((seg_start, idx - 1))
            in_seg = False
    if in_seg:
        segments.append((seg_start, len(flags) - 1))

    selected = set()
    n = len(flags)
    for start, end in segments:
        if (end - start + 1) < min_seg:
            continue
        left = max(0, start - pad)
        right = min(n - 1, end + pad)
        selected.update(range(left, right + 1))

    if selected:
        # 중간 구간을 끊지 않기 위해 앞/뒤 비활동만 제거한다.
        first_idx = min(selected)
        last_idx = max(selected)
        selected = set(range(first_idx, last_idx + 1))

    return selected


def _extract_base_features(frame_files):
    n = len(frame_files)
    feats = np.zeros((n, 6), dtype=np.float32)
    if n == 0:
        return feats

    first_idx = -1
    prev = None
    for idx, fpath in enumerate(frame_files):
        prev = _load_gray_small(fpath)
        if prev is not None:
            first_idx = idx
            break

    if first_idx < 0 or prev is None:
        return feats
    prev_edges = cv2.Canny(prev, 40, 120)

    for idx in range(first_idx + 1, n):
        cur = _load_gray_small(frame_files[idx])
        if cur is None:
            continue

        diff = cv2.absdiff(cur, prev)
        mean_diff = float(np.mean(diff) / 255.0)
        std_diff = float(np.std(diff) / 255.0)
        change_ratio = float(np.mean(diff > 18))

        cur_edges = cv2.Canny(cur, 40, 120)
        edge_diff = cv2.absdiff(cur_edges, prev_edges)
        edge_change_ratio = float(np.mean(edge_diff > 0))

        intensity_std = float(np.std(cur) / 255.0)
        texture_var = float(min(cv2.Laplacian(cur, cv2.CV_64F).var() / 1000.0, 1.0))

        feats[idx] = np.array(
            [mean_diff, std_diff, change_ratio, edge_change_ratio, intensity_std, texture_var],
            dtype=np.float32,
        )
        prev = cur
        prev_edges = cur_edges

    return feats


def build_feature_matrix(frame_files, temporal_window=5):
    """
    ML 학습/추론 공용 피처 행렬 생성.
    """
    base = _extract_base_features(frame_files)
    if base.shape[0] == 0:
        return base

    n, m = base.shape
    roll_mean = np.zeros((n, m), dtype=np.float32)
    roll_std = np.zeros((n, m), dtype=np.float32)
    delta = np.zeros((n, m), dtype=np.float32)
    for idx in range(n):
        start = max(0, idx - temporal_window + 1)
        window = base[start:idx + 1]
        roll_mean[idx] = np.mean(window, axis=0)
        roll_std[idx] = np.std(window, axis=0)
        if idx > 0:
            delta[idx] = base[idx] - base[idx - 1]
    return np.concatenate([base, roll_mean, roll_std, delta], axis=1)


def _rule_based_indices(
=======
def detect_active_frame_indices(
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
    frame_files,
    extract_fps,
    base_motion_threshold=0.01,
    percentile=60,
    quantile_scale=0.45,
    padding_seconds=2.0,
    gap_fill_seconds=2.0,
<<<<<<< HEAD
    min_segment_seconds=1.0,
    min_keep_ratio=0.2,
):
    if not frame_files:
        return set()

    feats = _extract_base_features(frame_files)
    motion_scores = feats[:, 0]

    valid_scores = motion_scores[1:]
=======
    min_keep_ratio=0.2,
):
    """
    프레임 간 차분 모션으로 분석 대상 프레임 인덱스를 반환한다.
    """
    if not frame_files:
        return set()

    motion_scores = [0.0] * len(frame_files)

    prev = _load_gray_small(frame_files[0])
    if prev is None:
        return set(range(len(frame_files)))

    for idx in range(1, len(frame_files)):
        cur = _load_gray_small(frame_files[idx])
        if cur is None:
            motion_scores[idx] = 0.0
            continue

        diff = cv2.absdiff(cur, prev)
        motion_scores[idx] = float(np.mean(diff) / 255.0)
        prev = cur

    valid_scores = np.array(motion_scores[1:], dtype=float)
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
    if valid_scores.size == 0:
        return set(range(len(frame_files)))

    dyn_threshold = float(np.percentile(valid_scores, percentile)) * quantile_scale
    threshold = max(base_motion_threshold, dyn_threshold)
    moving = [score >= threshold for score in motion_scores]
<<<<<<< HEAD
    moving = _fill_short_gaps(moving, max_gap=max(1, int(round(extract_fps * gap_fill_seconds))))

    selected = _flags_to_selected_indices(
        moving,
        extract_fps=extract_fps,
        padding_seconds=padding_seconds,
        min_segment_seconds=min_segment_seconds,
    )
    if len(selected) < int(len(frame_files) * min_keep_ratio):
        return set(range(len(frame_files)))
    return selected


def _smooth_probs(probs, window=5):
    if len(probs) == 0 or window <= 1:
        return probs
    kernel = np.ones(window, dtype=np.float32) / float(window)
    return np.convolve(probs, kernel, mode="same")


def _ml_based_indices(
    frame_files,
    extract_fps,
    model_path,
    min_keep_ratio=0.2,
):
    try:
        import joblib
    except ImportError:
        return None, "joblib 미설치"

    model_file = Path(model_path)
    if not model_file.exists():
        return None, f"모델 파일 없음: {model_file}"

    try:
        model_pkg = joblib.load(model_file)
    except Exception as e:
        return None, f"모델 로드 실패: {e}"

    estimator = model_pkg.get("model", model_pkg) if isinstance(model_pkg, dict) else model_pkg
    on_threshold = float(model_pkg.get("on_threshold", 0.56)) if isinstance(model_pkg, dict) else 0.56
    off_threshold = float(model_pkg.get("off_threshold", 0.42)) if isinstance(model_pkg, dict) else 0.42
    smooth_window = int(model_pkg.get("smooth_window", 5)) if isinstance(model_pkg, dict) else 5
    padding_seconds = float(model_pkg.get("padding_seconds", 1.5)) if isinstance(model_pkg, dict) else 1.5
    min_segment_seconds = float(model_pkg.get("min_segment_seconds", 1.0)) if isinstance(model_pkg, dict) else 1.0

    feats = build_feature_matrix(frame_files)
    if feats.shape[0] == 0:
        return set(), ""

    try:
        if hasattr(estimator, "predict_proba"):
            probs = estimator.predict_proba(feats)[:, 1]
        elif hasattr(estimator, "decision_function"):
            logits = estimator.decision_function(feats)
            probs = 1.0 / (1.0 + np.exp(-logits))
        else:
            probs = estimator.predict(feats).astype(float)
    except Exception as e:
        return None, f"모델 추론 실패: {e}"

    probs = _smooth_probs(np.asarray(probs, dtype=np.float32), window=max(1, smooth_window))

    flags = []
    active = False
    for p in probs:
        if not active and p >= on_threshold:
            active = True
        elif active and p <= off_threshold:
            active = False
        flags.append(active)

    flags = _fill_short_gaps(flags, max_gap=max(1, int(round(extract_fps * 0.8))))
    selected = _flags_to_selected_indices(
        flags,
        extract_fps=extract_fps,
        padding_seconds=padding_seconds,
        min_segment_seconds=min_segment_seconds,
    )

    if len(selected) < int(len(frame_files) * min_keep_ratio):
        return None, "선택 프레임 비율 과소"

    return selected, ""


def detect_active_frame_indices(
    frame_files,
    extract_fps,
    use_ml=True,
    model_path=DEFAULT_MODEL_PATH,
    min_keep_ratio=0.08,
    return_details=False,
):
    """
    분석 대상 프레임 인덱스를 반환한다.
    """
    if not frame_files:
        result = set()
        if return_details:
            return result, {"method": "rule", "reason": "입력 프레임 없음"}
        return result

    details = {"method": "rule", "reason": ""}
    if use_ml:
        selected_ml, reason = _ml_based_indices(
            frame_files=frame_files,
            extract_fps=extract_fps,
            model_path=model_path,
            min_keep_ratio=min_keep_ratio,
        )
        if selected_ml is not None:
            details = {"method": "ml", "reason": ""}
            if return_details:
                return selected_ml, details
            return selected_ml
        details = {"method": "rule", "reason": reason}

    selected_rule = _rule_based_indices(
        frame_files=frame_files,
        extract_fps=extract_fps,
        min_keep_ratio=min_keep_ratio,
    )
    if return_details:
        return selected_rule, details
    return selected_rule
=======

    # 짧은 정지 구간은 운동 중 간헐 정지로 보고 이어붙인다.
    max_gap = max(1, int(round(extract_fps * gap_fill_seconds)))
    moving_filled = moving[:]
    i = 0
    n = len(moving)
    while i < n:
        if moving[i]:
            i += 1
            continue
        start = i
        while i < n and not moving[i]:
            i += 1
        end = i - 1
        left_active = (start - 1) >= 0 and moving[start - 1]
        right_active = i < n and moving[i]
        if left_active and right_active and (end - start + 1) <= max_gap:
            for j in range(start, i):
                moving_filled[j] = True

    # 움직임 전후 버퍼를 붙여 준비/마무리 동작이 잘리지 않게 한다.
    padding = max(1, int(round(extract_fps * padding_seconds)))
    selected = set()
    for idx, is_moving in enumerate(moving_filled):
        if not is_moving:
            continue
        start = max(0, idx - padding)
        end = min(len(frame_files), idx + padding + 1)
        selected.update(range(start, end))

    # 중간 구간은 끊지 않고 앞/뒤 비활동 구간만 제거한다.
    if selected:
        first_idx = min(selected)
        last_idx = max(selected)
        selected = set(range(first_idx, last_idx + 1))

    # 선택 비율이 너무 낮으면 오검출로 보고 전체 프레임으로 폴백한다.
    if len(selected) < int(len(frame_files) * min_keep_ratio):
        return set(range(len(frame_files)))

    return selected
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
