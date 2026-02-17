from ds_modules.angle_utils import cal_angle


class ExerciseCounter:
    """공통 카운터 상태 관리."""

    def __init__(self):
        self.count = 0
<<<<<<< HEAD
        self.state = "idle"
        self.ready_frames = 0
        self.is_active = False
        self.inactive_frames = 0
=======
        self.state = 'idle'        # idle(대기) -> ready(준비) -> active(운동중)
        self.ready_frames = 0      # 준비 자세 유지 프레임 수
        self.is_active = False     # True일 때만 외부에서 평가 로직을 수행함
        self.inactive_frames = 0   # 운동 자세 이탈 프레임 수

        self.active_threshold = 10
        self.inactive_threshold = 6
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd

        self.active_threshold = 10
        self.inactive_threshold = 6

    def update(self, npts, current_phase=None):
        raise NotImplementedError

    def reset(self):
        self.count = 0
        self.state = "idle"
        self.ready_frames = 0
        self.is_active = False
        self.inactive_frames = 0

    def _deactivate(self, state_after):
        self.is_active = False
        self.ready_frames = 0
        self.inactive_frames = 0
        self.state = state_after


class PushUpCounter(ExerciseCounter):
    """푸시업 카운터 (기본/Phase 모드 겸용)."""

    def __init__(self):
        super().__init__()
        self.state = "up"
        self.required_sequence = {"top", "bottom"}
        self.min_required = 2
        self.visited_phases = set()
        self._count_gate_phase = None

<<<<<<< HEAD
    def _compute_metrics(self, npts):
=======
    def update(self, npts):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate('up')
            return self.count

        # 1. 각도 및 좌표 계산
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
        arm_l = cal_angle(npts["Left Shoulder"], npts["Left Elbow"], npts["Left Wrist"])
        arm_r = cal_angle(npts["Right Shoulder"], npts["Right Elbow"], npts["Right Wrist"])
        avg_arm = (arm_l + arm_r) / 2
        wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
        knee_y = (npts["Left Knee"][1] + npts["Right Knee"][1]) / 2
        return avg_arm, wrist_y, knee_y

    def update(self, npts, current_phase=None):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate("up")
                    self.visited_phases.clear()
                    self._count_gate_phase = None
            return self.count

        avg_arm, wrist_y, knee_y = self._compute_metrics(npts)

        # 준비 자세 감지
        if not self.is_active:
            if wrist_y > knee_y and avg_arm > 160:
                self.ready_frames += 1
            else:
                self.ready_frames = 0

            if self.ready_frames > self.active_threshold:
                self.is_active = True
<<<<<<< HEAD
                self.state = "up"
                self.inactive_frames = 0
                self.visited_phases.clear()
                self._count_gate_phase = None
            return self.count

        # 운동 자세 이탈 감지
=======
                self.state = 'up'
                self.inactive_frames = 0
                print(">>> 푸쉬업 시작 (Active Mode)")
            
            return self.count

        # 3. [운동 중] 카운팅 로직
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
        is_exercise_pose = wrist_y > (knee_y - 0.03)
        if is_exercise_pose:
            self.inactive_frames = 0
        else:
            self.inactive_frames += 1
            if self.inactive_frames > self.inactive_threshold:
<<<<<<< HEAD
                self._deactivate("up")
                self.visited_phases.clear()
                self._count_gate_phase = None
                return self.count

        # Phase 모드
        if current_phase is not None:
            if current_phase in self.required_sequence:
                self.visited_phases.add(current_phase)

            if current_phase == "top":
                matched = len(self.visited_phases & self.required_sequence)
                if matched >= self.min_required and self._count_gate_phase != "top":
                    self.count += 1
                    self.visited_phases.clear()
                    self._count_gate_phase = "top"
            else:
                self._count_gate_phase = None
            return self.count

        # 기본 모드 (각도 기반)
        if self.state == "up":
            if avg_arm < 100:
                self.state = "down"
        elif self.state == "down":
            if avg_arm > 160:
=======
                self._deactivate('up')
                return self.count

        # 상태: up(폄) -> down(굽힘) -> up(폄) = 1회
        if self.state == 'up':
            if avg_arm < 100: # 충분히 내려감
                self.state = 'down'
        
        elif self.state == 'down':
            if avg_arm > 160: # 충분히 올라옴
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
                self.count += 1
                self.state = "up"

        return self.count


class PullUpCounter(ExerciseCounter):
    """풀업 카운터 (기본/Phase 모드 겸용)."""

    def __init__(self):
        super().__init__()
<<<<<<< HEAD
        self.state = "down"
        self.required_sequence = {"top", "bottom"}
        self.min_required = 2
        self.visited_phases = set()
        self._count_gate_phase = None
=======
        self.state = 'down' # 시작 상태 (매달림)

    def update(self, npts):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate('down')
            return self.count
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd

    def _compute_metrics(self, npts):
        wrist_y = (npts["Left Wrist"][1] + npts["Right Wrist"][1]) / 2
        shoulder_y = (npts["Left Shoulder"][1] + npts["Right Shoulder"][1]) / 2
        nose_y = npts["Nose"][1]
        return wrist_y, shoulder_y, nose_y

    def update(self, npts, current_phase=None):
        if npts is None:
            if self.is_active:
                self.inactive_frames += 1
                if self.inactive_frames > self.inactive_threshold:
                    self._deactivate("down")
                    self.visited_phases.clear()
                    self._count_gate_phase = None
            return self.count

        wrist_y, shoulder_y, nose_y = self._compute_metrics(npts)

        # 준비 자세 감지
        if not self.is_active:
            if wrist_y < shoulder_y:
                self.ready_frames += 1
            else:
                self.ready_frames = 0

            if self.ready_frames > self.active_threshold:
                self.is_active = True
<<<<<<< HEAD
                self.state = "down"
                self.inactive_frames = 0
                self.visited_phases.clear()
                self._count_gate_phase = None
            return self.count

        # 운동 자세 이탈 감지
=======
                self.state = 'down'
                self.inactive_frames = 0
                print(">>> 풀업 시작 (Active Mode)")
            return self.count

        # 2. [운동 중]
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
        is_exercise_pose = wrist_y < (shoulder_y + 0.06)
        if is_exercise_pose:
            self.inactive_frames = 0
        else:
            self.inactive_frames += 1
            if self.inactive_frames > self.inactive_threshold:
<<<<<<< HEAD
                self._deactivate("down")
                self.visited_phases.clear()
                self._count_gate_phase = None
                return self.count

        # Phase 모드
        if current_phase is not None:
            if current_phase in self.required_sequence:
                self.visited_phases.add(current_phase)

            if current_phase == "bottom":
                matched = len(self.visited_phases & self.required_sequence)
                if matched >= self.min_required and self._count_gate_phase != "bottom":
                    self.count += 1
                    self.visited_phases.clear()
                    self._count_gate_phase = "bottom"
            else:
                self._count_gate_phase = None
            return self.count

        # 기본 모드 (코-손목 상대 위치 기반)
        if self.state == "down":
            if nose_y < wrist_y + 0.05:
                self.state = "up"
        elif self.state == "up":
=======
                self._deactivate('down')
                return self.count

        # 상태: down(매달림) -> up(올라감) -> down(내려옴) = 1회
        if self.state == 'down':
            # 올라감: 코가 손목 높이 근처
            if nose_y < wrist_y + 0.05: 
                self.state = 'up'
        
        elif self.state == 'up':
            # 내려옴: 코가 손목에서 멀어짐
>>>>>>> 307eaaf831a696b674a1873d496e5835bbfe9ebd
            if nose_y > wrist_y + 0.2:
                self.count += 1
                self.state = "down"

        return self.count
