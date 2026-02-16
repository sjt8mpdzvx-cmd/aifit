"""
모션 기반 분석 구간 선별 유틸.
"""
import cv2
import numpy as np


def _load_gray_small(img_path, size=(160, 90)):
    img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    small = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(small, (5, 5), 0)


def detect_active_frame_indices(
    frame_files,
    extract_fps,
    base_motion_threshold=0.01,
    percentile=60,
    quantile_scale=0.45,
    padding_seconds=2.0,
    gap_fill_seconds=2.0,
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
    if valid_scores.size == 0:
        return set(range(len(frame_files)))

    dyn_threshold = float(np.percentile(valid_scores, percentile)) * quantile_scale
    threshold = max(base_motion_threshold, dyn_threshold)
    moving = [score >= threshold for score in motion_scores]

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
