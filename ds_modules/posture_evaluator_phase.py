"""
규칙 기반 자세 평가기 - Phase별 평가 버전

COCO 17 + 가상 키포인트 기반으로 푸시업/풀업 자세를 검증하고
Phase별로 다른 평가 기준을 적용합니다.

주요 개선사항:
- Phase별로 다른 평가 항목 적용
- 메모리 누수 방지 (deque 사용)
- 매직 넘버 상수화
- 타입 힌팅 추가
"""
import numpy as np
from collections import deque
from typing import Dict, List, Optional
import logging

from ds_modules.angle_utils import cal_angle, cal_distance

logger = logging.getLogger(__name__)


# ─── 푸시업 평가 ───────────────────────────────────────────

class PushUpEvaluator:
    """
    푸시업 자세 평가기 (Phase별 평가)
    
    Phase별 평가 항목:
    - top: 팔 펴짐, 등 직선, 손 위치
    - descending: 등 직선, 손 위치, 제어된 속도
    - bottom: 팔 구부림, 등 직선, 손 위치, 가슴 이동
    - ascending: 등 직선, 손 위치, 제어된 속도
    """

    # 평가 기준 상수
    ARM_EXTENDED = 160            # 팔 펴짐 기준 (top)
    ARM_BENT = 120                # 팔 구부림 기준 (bottom)
    BACK_STRAIGHT_THRESHOLD = 160 # 등 직선 기준
    HAND_POSITION_THRESHOLD = 0.09 # 손 위치 기준
    CHEST_MOVEMENT_THRESHOLD = 0.00024  # 가슴 이동 기준
    HISTORY_SIZE = 30

    def __init__(self, history_size: Optional[int] = None):
        self.history_size = history_size or self.HISTORY_SIZE
        self.waist_y_history = deque(maxlen=self.history_size)

    def reset(self):
        """평가기 초기화"""
        self.waist_y_history.clear()

    def evaluate(self, npts: Optional[Dict[str, List[float]]], phase: str = 'bottom') -> Dict:
        """
        Phase별로 자세 평가
        
        Args:
            npts: 정규화된 키포인트 dict
            phase: 'ready', 'top', 'descending', 'bottom', 'ascending'
            
        Returns:
            {"score": float, "errors": [str], "details": {...}}
        """
        if npts is None:
            return {"score": 0.0, "errors": ["키포인트 없음"], "details": {}}
        
        # Phase별로 다른 평가 함수 호출
        if phase == 'top':
            return self._evaluate_top(npts)
        elif phase == 'descending':
            return self._evaluate_descending(npts)
        elif phase == 'bottom':
            return self._evaluate_bottom(npts)
        elif phase == 'ascending':
            return self._evaluate_ascending(npts)
        else:  # ready
            return {"score": 1.0, "errors": [], "details": {}}
    
    def _evaluate_top(self, npts: Dict) -> Dict:
        """
        최고점 평가: 팔이 완전히 펴졌는가?
        
        체크 항목:
        1. 팔 펴짐 (> 160도)
        2. 등 직선 (>= 160도)
        3. 손 위치 (<= 0.09)
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 3
        
        try:
            # 1. 팔 펴짐
            arm_l = cal_angle(npts["Left Shoulder"], npts["Left Elbow"], npts["Left Wrist"])
            arm_r = cal_angle(npts["Right Shoulder"], npts["Right Elbow"], npts["Right Wrist"])
            arm_avg = (arm_l + arm_r) / 2
            
            if arm_avg > self.ARM_EXTENDED:
                details["arm_extended"] = {
                    "value": round(arm_avg, 1),
                    "status": "ok",
                    "feedback": "팔 펴짐 충분"
                }
                checks_passed += 1
            else:
                details["arm_extended"] = {
                    "value": round(arm_avg, 1),
                    "status": "error",
                    "feedback": "팔을 완전히 펴주세요"
                }
                errors.append("팔을 완전히 펴주세요")
            
            # 2. 등 직선
            back_angle = cal_angle(npts["Neck"], npts["Waist"], npts["Ankle_C"])
            if back_angle >= self.BACK_STRAIGHT_THRESHOLD:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "ok",
                    "feedback": "등 자세 양호"
                }
                checks_passed += 1
            else:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "error",
                    "feedback": "허리를 펴세요"
                }
                errors.append("허리를 펴세요")
            
            # 3. 손 위치
            waist_x = npts["Waist"][0]
            hand_center_x = (npts["Left Wrist"][0] + npts["Right Wrist"][0]) / 2
            hand_offset = abs(waist_x - hand_center_x)
            
            if hand_offset <= self.HAND_POSITION_THRESHOLD:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "ok",
                    "feedback": "손 위치 적절"
                }
                checks_passed += 1
            else:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "error",
                    "feedback": "양손을 균등하게 벌려주세요"
                }
                errors.append("양손을 균등하게 벌려주세요")
            
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Top 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_descending(self, npts: Dict) -> Dict:
        """
        내려가는 중 평가: 자세를 유지하고 있는가?
        
        체크 항목:
        1. 등 직선
        2. 손 위치
        (팔 각도는 체크 안 함 - 변화하는 중)
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 2
        
        try:
            # 1. 등 직선
            back_angle = cal_angle(npts["Neck"], npts["Waist"], npts["Ankle_C"])
            if back_angle >= self.BACK_STRAIGHT_THRESHOLD:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "ok",
                    "feedback": "등 자세 유지 중"
                }
                checks_passed += 1
            else:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "error",
                    "feedback": "허리를 펴세요"
                }
                errors.append("허리를 펴세요")
            
            # 2. 손 위치
            waist_x = npts["Waist"][0]
            hand_center_x = (npts["Left Wrist"][0] + npts["Right Wrist"][0]) / 2
            hand_offset = abs(waist_x - hand_center_x)
            
            if hand_offset <= self.HAND_POSITION_THRESHOLD:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "ok",
                    "feedback": "손 위치 유지 중"
                }
                checks_passed += 1
            else:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "error",
                    "feedback": "양손을 균등하게 유지하세요"
                }
                errors.append("양손을 균등하게 유지하세요")
            
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Descending 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_bottom(self, npts: Dict) -> Dict:
        """
        최저점 평가: 충분히 내려갔는가? (가장 엄격)
        
        체크 항목:
        1. 팔 구부림 (< 120도)
        2. 등 직선
        3. 손 위치
        4. 가슴 이동 (분산)
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 4
        
        try:
            # 1. 팔 구부림
            arm_l = cal_angle(npts["Left Shoulder"], npts["Left Elbow"], npts["Left Wrist"])
            arm_r = cal_angle(npts["Right Shoulder"], npts["Right Elbow"], npts["Right Wrist"])
            arm_avg = (arm_l + arm_r) / 2
            
            if arm_avg < self.ARM_BENT:
                details["arm_bent"] = {
                    "value": round(arm_avg, 1),
                    "status": "ok",
                    "feedback": "팔 구부림 충분"
                }
                checks_passed += 1
            else:
                details["arm_bent"] = {
                    "value": round(arm_avg, 1),
                    "status": "error",
                    "feedback": "더 깊이 내려가세요"
                }
                errors.append("더 깊이 내려가세요")
            
            # 2. 등 직선
            back_angle = cal_angle(npts["Neck"], npts["Waist"], npts["Ankle_C"])
            if back_angle >= self.BACK_STRAIGHT_THRESHOLD:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "ok",
                    "feedback": "등 자세 양호"
                }
                checks_passed += 1
            else:
                details["back_straight"] = {
                    "value": round(back_angle, 1),
                    "status": "error",
                    "feedback": "허리를 펴세요"
                }
                errors.append("허리를 펴세요")
            
            # 3. 손 위치
            waist_x = npts["Waist"][0]
            hand_center_x = (npts["Left Wrist"][0] + npts["Right Wrist"][0]) / 2
            hand_offset = abs(waist_x - hand_center_x)
            
            if hand_offset <= self.HAND_POSITION_THRESHOLD:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "ok",
                    "feedback": "손 위치 적절"
                }
                checks_passed += 1
            else:
                details["hand_position"] = {
                    "value": round(hand_offset, 4),
                    "status": "error",
                    "feedback": "양손을 균등하게 벌려주세요"
                }
                errors.append("양손을 균등하게 벌려주세요")
            
            # 4. 가슴 이동
            self.waist_y_history.append(npts["Waist"][1])
            
            if len(self.waist_y_history) >= 3:
                chest_var = float(np.var(self.waist_y_history))
            else:
                chest_var = self.CHEST_MOVEMENT_THRESHOLD  # 데이터 부족 시 패스
            
            if chest_var >= self.CHEST_MOVEMENT_THRESHOLD:
                details["chest_movement"] = {
                    "value": round(chest_var, 6),
                    "status": "ok",
                    "feedback": "가슴 이동 충분"
                }
                checks_passed += 1
            else:
                details["chest_movement"] = {
                    "value": round(chest_var, 6),
                    "status": "warning",
                    "feedback": "가슴을 충분히 내려주세요"
                }
                errors.append("가슴을 충분히 내려주세요")
            
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Bottom 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_ascending(self, npts: Dict) -> Dict:
        """
        올라가는 중 평가: descending과 동일
        """
        return self._evaluate_descending(npts)


# ─── 풀업 평가 ───────────────────────────────────────────

class PullUpEvaluator:
    """
    풀업 자세 평가기 (Phase별 평가)
    
    Phase별 평가 항목:
    - bottom: 어깨 패킹, 몸 흔들림
    - ascending: 어깨 패킹, 팔꿈치 방향, 몸 흔들림
    - top: 고개 숙임, 어깨 패킹, 팔꿈치 방향, 몸 흔들림 (전체)
    - descending: 어깨 패킹, 몸 흔들림
    """

    # 평가 기준 상수
    HEAD_TILT_THRESHOLD = 0.01
    SHOULDER_PACKING_THRESHOLD = 0.005
    ELBOW_FLARE_RATIO = 1.3
    BODY_SWAY_THRESHOLD = 0.0006
    HISTORY_SIZE = 30

    def __init__(self, history_size: Optional[int] = None):
        self.history_size = history_size or self.HISTORY_SIZE
        self.waist_x_history = deque(maxlen=self.history_size)

    def reset(self):
        """평가기 초기화"""
        self.waist_x_history.clear()

    def evaluate(self, npts: Optional[Dict[str, List[float]]], phase: str = 'top') -> Dict:
        """
        Phase별로 자세 평가
        
        Args:
            npts: 정규화된 키포인트 dict
            phase: 'ready', 'bottom', 'ascending', 'top', 'descending'
            
        Returns:
            {"score": float, "errors": [str], "details": {...}}
        """
        if npts is None:
            return {"score": 0.0, "errors": ["키포인트 없음"], "details": {}}
        
        # Phase별로 다른 평가 함수 호출
        if phase == 'bottom':
            return self._evaluate_bottom(npts)
        elif phase == 'ascending':
            return self._evaluate_ascending(npts)
        elif phase == 'top':
            return self._evaluate_top(npts)
        elif phase == 'descending':
            return self._evaluate_descending(npts)
        else:  # ready
            return {"score": 1.0, "errors": [], "details": {}}
    
    def _evaluate_bottom(self, npts: Dict) -> Dict:
        """
        최저점 평가: 매달린 자세가 올바른가?
        
        체크 항목:
        1. 어깨 패킹
        2. 몸 흔들림
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 2
        
        try:
            # 1. 어깨 패킹
            shoulder_mid_y = (npts["Left Shoulder"][1] + npts["Right Shoulder"][1]) / 2
            neck_y = npts["Neck"][1]
            
            if shoulder_mid_y >= neck_y - self.SHOULDER_PACKING_THRESHOLD:
                details["shoulder_packing"] = {
                    "value": round(shoulder_mid_y - neck_y, 4),
                    "status": "ok",
                    "feedback": "어깨 패킹 유지 중"
                }
                checks_passed += 1
            else:
                details["shoulder_packing"] = {
                    "value": round(shoulder_mid_y - neck_y, 4),
                    "status": "error",
                    "feedback": "어깨를 내려주세요"
                }
                errors.append("어깨를 내려주세요")
            
            # 2. 몸 흔들림
            self.waist_x_history.append(npts["Waist"][0])
            
            if len(self.waist_x_history) >= 3:
                waist_var = float(np.var(self.waist_x_history))
            else:
                waist_var = 0.0
            
            if waist_var <= self.BODY_SWAY_THRESHOLD:
                details["body_sway"] = {
                    "value": round(waist_var, 6),
                    "status": "ok",
                    "feedback": "몸 안정"
                }
                checks_passed += 1
            else:
                details["body_sway"] = {
                    "value": round(waist_var, 6),
                    "status": "error",
                    "feedback": "제자리에서 운동하세요"
                }
                errors.append("제자리에서 운동하세요")
            
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Bottom 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_ascending(self, npts: Dict) -> Dict:
        """
        올라가는 중 평가
        
        체크 항목:
        1. 어깨 패킹
        2. 팔꿈치 방향
        3. 몸 흔들림
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 3
        
        try:
            # 1. 어깨 패킹
            shoulder_mid_y = (npts["Left Shoulder"][1] + npts["Right Shoulder"][1]) / 2
            neck_y = npts["Neck"][1]
            
            if shoulder_mid_y >= neck_y - self.SHOULDER_PACKING_THRESHOLD:
                details["shoulder_packing"] = {
                    "value": round(shoulder_mid_y - neck_y, 4),
                    "status": "ok",
                    "feedback": "어깨 패킹 유지 중"
                }
                checks_passed += 1
            else:
                details["shoulder_packing"] = {
                    "value": round(shoulder_mid_y - neck_y, 4),
                    "status": "error",
                    "feedback": "어깨를 내려주세요"
                }
                errors.append("어깨를 내려주세요")
            
            # 2. 팔꿈치 방향
            elbow_dist = cal_distance(npts["Left Elbow"], npts["Right Elbow"])
            shoulder_dist = cal_distance(npts["Left Shoulder"], npts["Right Shoulder"])
            
            if shoulder_dist > 1e-6:
                elbow_ratio = elbow_dist / shoulder_dist
                
                if elbow_ratio <= self.ELBOW_FLARE_RATIO:
                    details["elbow_direction"] = {
                        "value": round(elbow_ratio, 2),
                        "status": "ok",
                        "feedback": "팔꿈치 방향 양호"
                    }
                    checks_passed += 1
                else:
                    details["elbow_direction"] = {
                        "value": round(elbow_ratio, 2),
                        "status": "error",
                        "feedback": "팔꿈치를 몸쪽으로 당기세요"
                    }
                    errors.append("팔꿈치를 몸쪽으로 당기세요")
            else:
                checks_passed += 1  # 측정 불가 시 패스
            
            # 3. 몸 흔들림
            self.waist_x_history.append(npts["Waist"][0])
            
            if len(self.waist_x_history) >= 3:
                waist_var = float(np.var(self.waist_x_history))
            else:
                waist_var = 0.0
            
            if waist_var <= self.BODY_SWAY_THRESHOLD:
                details["body_sway"] = {
                    "value": round(waist_var, 6),
                    "status": "ok",
                    "feedback": "몸 안정"
                }
                checks_passed += 1
            else:
                details["body_sway"] = {
                    "value": round(waist_var, 6),
                    "status": "error",
                    "feedback": "제자리에서 운동하세요"
                }
                errors.append("제자리에서 운동하세요")
            
        except (KeyError, TypeError, ValueError, ZeroDivisionError) as e:
            logger.warning(f"Ascending 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_top(self, npts: Dict) -> Dict:
        """
        최고점 평가: 턱이 충분히 올라왔는가? (전체 체크)
        
        체크 항목:
        1. 고개 숙임
        2. 어깨 패킹
        3. 팔꿈치 방향
        4. 몸 흔들림
        """
        errors = []
        details = {}
        checks_passed = 0
        total_checks = 4
        
        try:
            # 1. 고개 숙임
            eye_nose_mid_y = ((npts["Left Eye"][1] + npts["Right Eye"][1]) / 2 + npts["Nose"][1]) / 2
            ear_mid_y = (npts["Left Ear"][1] + npts["Right Ear"][1]) / 2
            head_diff = eye_nose_mid_y - ear_mid_y
            
            if head_diff <= self.HEAD_TILT_THRESHOLD:
                details["head_tilt"] = {
                    "value": round(head_diff, 4),
                    "status": "ok",
                    "feedback": "고개 자세 양호"
                }
                checks_passed += 1
            else:
                details["head_tilt"] = {
                    "value": round(head_diff, 4),
                    "status": "error",
                    "feedback": "고개를 숙이지 마세요"
                }
                errors.append("고개를 숙이지 마세요")
            
            # 2~4는 ascending과 동일
            ascending_result = self._evaluate_ascending(npts)
            
            # ascending 결과 병합
            for key in ["shoulder_packing", "elbow_direction", "body_sway"]:
                if key in ascending_result["details"]:
                    details[key] = ascending_result["details"][key]
                    if ascending_result["details"][key]["status"] == "ok":
                        checks_passed += 1
            
            errors.extend(ascending_result["errors"])
            
        except (KeyError, TypeError, ValueError) as e:
            logger.warning(f"Top 평가 중 오류: {e}")
            return {"score": 0.0, "errors": ["평가 실패"], "details": {}}
        
        score = checks_passed / total_checks
        return {"score": round(score, 2), "errors": errors, "details": details}
    
    def _evaluate_descending(self, npts: Dict) -> Dict:
        """
        내려가는 중 평가: bottom과 동일
        """
        return self._evaluate_bottom(npts)
