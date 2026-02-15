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
        
        # [수정] 30 -> 10 (약 0.3초만 자세 잡으면 바로 시작하도록 완화)
        self.active_threshold = 10 

    def update(self, npts):
        raise NotImplementedError

    def reset(self):
        self.count = 0
        self.state = 'idle'
        self.ready_frames = 0
        self.is_active = False


class PushUpCounter(ExerciseCounter):
    """푸시업: 엎드려서 팔을 펴고 대기 시 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'up' # 시작 상태 (팔 폄)

    def update(self, npts):
        if npts is None: return self.count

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
                print(">>> 푸쉬업 시작 (Active Mode)")
            
            return self.count

        # 3. [운동 중] 카운팅 로직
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
        if npts is None: return self.count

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
                print(">>> 풀업 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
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


class SquatCounter(ExerciseCounter):
    """스쿼트: 서 있는 자세(무릎 폄)로 대기 시 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'stand'

    def update(self, npts):
        if npts is None: return self.count
        
        angle_l = cal_angle(npts["Left Hip"], npts["Left Knee"], npts["Left Ankle"])
        angle_r = cal_angle(npts["Right Hip"], npts["Right Knee"], npts["Right Ankle"])
        knee_angle = min(angle_l, angle_r)

        # 1. [준비 감지]
        if not self.is_active:
            # 조건: 무릎이 거의 펴져 있음 (165도 이상)
            if knee_angle > 165: 
                self.ready_frames += 1
            else:
                self.ready_frames = 0
            
            # 스쿼트는 준비 시간이 조금 더 길게
            if self.ready_frames > self.active_threshold + 10: 
                self.is_active = True
                self.state = 'stand'
                print(">>> 스쿼트 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
        if self.state == 'stand':
            if knee_angle < 100: # 앉음
                self.state = 'squat'
        elif self.state == 'squat':
            if knee_angle > 160: # 일어남
                self.count += 1
                self.state = 'stand'

        return self.count


class LateralRaiseCounter(ExerciseCounter):
    """사레레: 차렷 자세(손이 엉덩이 근처)로 대기 시 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'down'

    def update(self, npts):
        if npts is None: return self.count

        l_wrist_y = npts["Left Wrist"][1]
        l_hip_y = npts["Left Hip"][1]
        l_shoulder_y = npts["Left Shoulder"][1]

        # 1. [준비 감지]
        if not self.is_active:
            # 조건: 손목이 엉덩이 근처 혹은 아래
            if l_wrist_y > l_hip_y - 0.1:
                self.ready_frames += 1
            else:
                self.ready_frames = 0
            
            if self.ready_frames > self.active_threshold:
                self.is_active = True
                self.state = 'down'
                print(">>> 사레레 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
        if self.state == 'down':
            # 팔을 올림 (손목이 어깨 높이)
            if l_wrist_y <= l_shoulder_y + 0.1:
                self.state = 'up'
        elif self.state == 'up':
            # 팔을 내림
            if l_wrist_y > l_hip_y - 0.1:
                self.count += 1
                self.state = 'down'
        
        return self.count


class LungeCounter(ExerciseCounter):
    """런지: 서 있는 자세에서 시작"""
    def __init__(self):
        super().__init__()
        self.state = 'stand'

    def update(self, npts):
        if npts is None: return self.count

        angle_l = cal_angle(npts["Left Hip"], npts["Left Knee"], npts["Left Ankle"])
        angle_r = cal_angle(npts["Right Hip"], npts["Right Knee"], npts["Right Ankle"])
        min_angle = min(angle_l, angle_r)

        # 1. [준비 감지]
        if not self.is_active:
            if min_angle > 160: # 양 다리 펴짐
                self.ready_frames += 1
            else:
                self.ready_frames = 0
            
            if self.ready_frames > self.active_threshold:
                self.is_active = True
                self.state = 'stand'
                print(">>> 런지 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
        if self.state == 'stand':
            if min_angle < 95: # 앉음
                self.state = 'lunge'
        elif self.state == 'lunge':
            if min_angle > 150: # 일어남
                self.count += 1
                self.state = 'stand'
        
        return self.count