"""
운동 카운터 (상태 머신 및 준비 자세 감지 기반)

각 운동별로 '준비 자세(Ready)'를 일정 시간 유지해야만 
'운동 모드(Active)'로 진입하여 카운팅과 평가를 시작합니다.
"""
from ds_modules.angle_utils import cal_angle

class ExerciseCounter:
    """모든 카운터의 부모 클래스: 공통 상태 관리 로직"""
    def __init__(self):
        self.count = 0
        self.state = 'idle'        # idle(대기) -> ready(준비) -> active(운동중)
        self.ready_frames = 0      # 준비 자세 유지 프레임 수
        self.is_active = False     # True일 때만 외부에서 평가 로직을 수행함
        self.inactive_frames = 0   # 운동 자세 이탈 프레임 수

        self.active_threshold = 10
        self.inactive_threshold = 6

    def update(self, npts):
        raise NotImplementedError

    def reset(self):
        self.count = 0
        self.state = 'idle'
        self.ready_frames = 0
        self.is_active = False
        self.inactive_frames = 0

    def _deactivate(self, state_after):
        self.is_active = False
        self.ready_frames = 0
        self.inactive_frames = 0
        self.state = state_after


class PushUpCounter(ExerciseCounter):
    """푸시업: 엎드려서 팔을 펴고 대기 시 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'up' # 시작 상태 (팔 폄)

    def update(self, npts):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate('up')
            return self.count

        # 1. 각도 및 좌표 계산
        arm_l = cal_angle(npts["Left Shoulder"], npts["Left Elbow"], npts["Left Wrist"])
        arm_r = cal_angle(npts["Right Shoulder"], npts["Right Elbow"], npts["Right Wrist"])
        avg_arm = (arm_l + arm_r) / 2
        
        wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
        knee_y = (npts["Left Knee"][1] + npts["Right Knee"][1]) / 2

        # 2. [준비 감지] Active 상태가 아닐 때
        if not self.is_active:
            # 조건: 손목이 무릎보다 아래(Y값이 큼) & 팔이 160도 이상 펴짐
            if wrist_y > knee_y and avg_arm > 160:
                self.ready_frames += 1
            else:
                self.ready_frames = 0
            
            # 임계값 넘으면 Active 전환
            if self.ready_frames > self.active_threshold:
                self.is_active = True
                self.state = 'up'
                self.inactive_frames = 0
                print(">>> 푸쉬업 시작 (Active Mode)")
            
            return self.count

        # 3. [운동 중] 카운팅 로직
        is_exercise_pose = wrist_y > (knee_y - 0.03)
        if is_exercise_pose:
            self.inactive_frames = 0
        else:
            self.inactive_frames += 1
            if self.inactive_frames > self.inactive_threshold:
                self._deactivate('up')
                return self.count

        # 상태: up(폄) -> down(굽힘) -> up(폄) = 1회
        if self.state == 'up':
            if avg_arm < 100: # 충분히 내려감
                self.state = 'down'
        
        elif self.state == 'down':
            if avg_arm > 160: # 충분히 올라옴
                self.count += 1
                self.state = 'up'
        
        return self.count


class PullUpCounter(ExerciseCounter):
    """풀업: 철봉에 매달려(손이 어깨 위) 대기 시 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'down' # 시작 상태 (매달림)

    def update(self, npts):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate('down')
            return self.count

        wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
        shoulder_y = (npts["Left Shoulder"][1] + npts["Right Shoulder"][1]) / 2
        nose_y = npts["Nose"][1]

        # 1. [준비 감지]
        if not self.is_active:
            # 조건: 손목이 어깨보다 높이 있음 (Y좌표가 더 작음)
            if wrist_y < shoulder_y:
                self.ready_frames += 1
            else:
                self.ready_frames = 0
            
            if self.ready_frames > self.active_threshold:
                self.is_active = True
                self.state = 'down'
                self.inactive_frames = 0
                print(">>> 풀업 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
        is_exercise_pose = wrist_y < (shoulder_y + 0.06)
        if is_exercise_pose:
            self.inactive_frames = 0
        else:
            self.inactive_frames += 1
            if self.inactive_frames > self.inactive_threshold:
                self._deactivate('down')
                return self.count

        # 상태: down(매달림) -> up(올라감) -> down(내려옴) = 1회
        if self.state == 'down':
            # 올라감: 코가 손목 높이 근처
            if nose_y < wrist_y + 0.05: 
                self.state = 'up'
        
        elif self.state == 'up':
            # 내려옴: 코가 손목에서 멀어짐
            if nose_y > wrist_y + 0.2:
                self.count += 1
                self.state = 'down'

        return self.count
