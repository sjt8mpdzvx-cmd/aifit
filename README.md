# aifit

## Activity Frame Filter (ML)

앱의 `ML 프레임 필터 사용(실험)` 옵션은 `data/models/activity_filter.pkl` 모델이 있을 때 자동 적용됩니다.  
모델이 없거나 로드에 실패하면 규칙 기반 필터로 자동 폴백됩니다.

### 1) 라벨 템플릿 생성

```bash
python preprocess/scripts/prepare_activity_labels.py --samples-per-video 80 --output labels.csv
```

- 생성된 `labels.csv`에서 `label` 값을 `-1 -> 0/1`로 수정합니다.
- `1`: 운동 수행 프레임, `0`: 휴식/전환/비운동 프레임

필요 시 라벨링용 이미지만 별도 복사할 수 있습니다.

```bash
python preprocess/scripts/prepare_activity_labels.py --samples-per-video 80 --output labels.csv --copy-dir preprocess/data/label_samples
```

### 2) 라벨 파일 형식

`labels.csv`는 아래 두 형식 중 하나를 사용합니다.

형식 A:

```csv
frame_path,label
data/extracted/frames/sample/sample_frame000001.jpg,1
data/extracted/frames/sample/sample_frame000002.jpg,0
```

형식 B:

```csv
video_dir,frame_idx,label
data/extracted/frames/sample,1,1
data/extracted/frames/sample,2,0
```

### 3) 모델 학습

```bash
python preprocess/scripts/train_activity_filter.py --labels labels.csv
```
