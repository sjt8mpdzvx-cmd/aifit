from ds_modules.angle_utils import cal_angle

class ExerciseCounter:
    """엄격한 시퀀스 기반 카운터 부모 클래스"""
    def __init__(self):
        self.count = 0
<<<<<<< HEAD
        self.is_active = False
        self.ready_frames = 0
        self.active_threshold = 10
        self.required_sequence = set()  # 필수 Phase
        self.min_required = 2           # 최소 필요 개수
        self.visited_phases = set()
=======
        self.state = 'idle'        # idle(대기) -> ready(준비) -> active(운동중)
        self.ready_frames = 0      # 준비 자세 유지 프레임 수
        self.is_active = False     # True일 때만 외부에서 평가 로직을 수행함
        self.inactive_frames = 0   # 운동 자세 이탈 프레임 수

        self.active_threshold = 10
        self.inactive_threshold = 6

    def update(self, npts):
        raise NotImplementedError
>>>>>>> 307eaaf (add frame filtering feature)

    def reset(self):
        self.count = 0
        self.is_active = False
<<<<<<< HEAD
        self.ready_frames = 0
        self.visited_phases = set()
=======
        self.inactive_frames = 0

    def _deactivate(self, state_after):
        self.is_active = False
        self.ready_frames = 0
        self.inactive_frames = 0
        self.state = state_after
>>>>>>> 307eaaf (add frame filtering feature)


class PushUpCounter(ExerciseCounter):
    """푸시업 시퀀스 기반 카운터"""
    def __init__(self):
        super().__init__()
<<<<<<< HEAD
        self.required_sequence = {'top', 'bottom'}  # ✅ bottom (typo 수정)
        self.min_required = 2
=======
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
>>>>>>> 307eaaf (add frame filtering feature)
        
    def update(self, npts, current_phase):
        if npts is None: 
            return self.count

        # 1. 준비 감지 (Active 전환)
        if not self.is_active:
<<<<<<< HEAD
            try:
                arm_l = cal_angle(npts["Left Shoulder"], npts["Left Elbow"], npts["Left Wrist"])
                arm_r = cal_angle(npts["Right Shoulder"], npts["Right Elbow"], npts["Right Wrist"])
                avg_arm = (arm_l + arm_r) / 2
                wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
                knee_y = (npts["Left Knee"][1] + npts["Right Knee"][1]) / 2

                if wrist_y > knee_y and avg_arm > 160:
                    self.ready_frames += 1
                else:
                    self.ready_frames = 0
                
                if self.ready_frames > self.active_threshold:
                    self.is_active = True
                    print(">>> 푸시업 시작")
            except (KeyError, TypeError, ValueError):
                pass
            
            return self.count

        # 2. Phase 기록
        if current_phase in self.required_sequence:
            self.visited_phases.add(current_phase)

        # 3. 카운팅 (top에서 체크)
        if current_phase == 'top':
            matched = len(self.visited_phases & self.required_sequence)
            
            # ✅ min_required 활용
            if matched >= self.min_required:
=======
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
>>>>>>> 307eaaf (add frame filtering feature)
                self.count += 1
                print(f"★ 푸시업 {self.count}회 성공 ({matched}/2 phases)")
                self.visited_phases = set()
        
        return self.count


class PullUpCounter(ExerciseCounter):
    """풀업 시퀀스 기반 카운터"""
    def __init__(self):
        super().__init__()
        self.required_sequence = {'top', 'bottom'}  # ✅ bottom (typo 수정)
        self.min_required = 2

<<<<<<< HEAD
    def update(self, npts, current_phase):
        if npts is None: 
            return self.count

        # 1. 준비 감지
        if not self.is_active:
            try:
                wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
                shoulder_y = (npts["Left Shoulder"][1] + npts["Right Shoulder"][1]) / 2
                
                if wrist_y < shoulder_y:  # 손이 어깨보다 위
                    self.ready_frames += 1
                else:
                    self.ready_frames = 0
                
                if self.ready_frames > self.active_threshold:
                    self.is_active = True
                    print(">>> 풀업 시작")
            except (KeyError, TypeError, ValueError):
                pass
            
            return self.count
=======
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
>>>>>>> 307eaaf (add frame filtering feature)

        # 2. Phase 기록
        if current_phase in self.required_sequence:
            self.visited_phases.add(current_phase)

        # 3. 카운팅 (bottom에서 체크)
        if current_phase == 'bottom':
            matched = len(self.visited_phases & self.required_sequence)
            
            # ✅ min_required 활용
            if matched >= self.min_required:
                self.count += 1
                print(f"★ 풀업 {self.count}회 성공 ({matched}/2 phases)")
                self.visited_phases = set()
        
        return self.count