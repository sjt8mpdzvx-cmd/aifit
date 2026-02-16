import streamlit as st
import pandas as pd
import json
import cv2
from pathlib import Path
import sys

# ---------- 1. 경로 및 초기 설정 ----------
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "preprocess" / "scripts"))

from utils.visualization import draw_skeleton_on_frame

st.set_page_config(page_title="AI Pose Coach | Phase Report", page_icon="📊", layout="wide")

# ---------- 2. Modern Dark Dashboard CSS ----------
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
    * { font-family: 'Pretendard', sans-serif; }
    
    .stApp {
        background-color: #0e1117;
        color: #f5f1da;
    }

    .report-header {
        text-align: center;
        padding: 3rem 0;
        background: linear-gradient(180deg, rgba(231, 227, 196, 0.05) 0%, rgba(14, 17, 23, 0) 100%);
        margin-bottom: 2rem;
    }
    
    .section-label {
        color: #e7e3c4;
        font-size: 1.5rem;
        font-weight: 700;
        margin: 2.5rem 0 1.5rem 0;
        border-left: 4px solid #e7e3c4;
        padding-left: 15px;
    }

    .metric-container {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 1.5rem;
        text-align: center;
    }

    .grade-badge {
        font-size: 2.5rem;
        font-weight: 800;
        color: #e7e3c4;
        margin: 10px 0;
    }

    div.stButton > button {
        border-radius: 50px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .chart-box {
        background: rgba(255, 255, 255, 0.02);
        padding: 25px;
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        margin-bottom: 20px;
    }
    
    .phase-info-tag {
        display: inline-block;
        padding: 4px 12px;
        background: #e7e3c4;
        color: #1c1c1c;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.9rem;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ---------- 3. 결과 확인 및 예외 처리 ----------
if 'analysis_results' not in st.session_state or st.session_state.analysis_results is None:
    st.warning("⚠️ 분석 결과가 없습니다.")
    if st.button("🏠 홈으로 돌아가기"):
        st.switch_page("pages/home.py")
    st.stop()

res = st.session_state.analysis_results
kp_list = res["keypoints"]
frame_scores = res.get("frame_scores", [])
error_frames = res.get("error_frames", [])

if not frame_scores:
    st.error("### ❌ 운동 동작이 감지되지 않았습니다.")
    st.info("준비 자세를 명확히 취했는지, 전신이 모두 나오는지 확인해 주세요.")
    if st.button("🔄 다시 분석하기"):
        st.switch_page("pages/uploadvid.py")
    st.stop()

# ---------- 4. 대시보드 상단 (핵심 지표) ----------
st.markdown('<div class="report-header"><h1>ANALYSIS REPORT</h1></div>', unsafe_allow_html=True)

st.markdown('<div class="section-label">핵심 지표</div>', unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)
with col1: st.metric("총 프레임", f"{res['total_frames']}개")
with col2: st.metric("키포인트 성공", f"{res.get('success_count', len(kp_list))}개")
with col3: st.metric("추출 FPS", f"{res['fps']}fps")
with col4: st.metric("영상 길이", f"{res['duration']}초")

# 자세 종합 평가 카드
m1, m2, m3 = st.columns(3)
scores = [fs["score"] for fs in frame_scores]
avg_score = sum(scores) / len(scores) if scores else 0

if avg_score >= 0.9: grade, color = "S CLASS", "#FFD700"
elif avg_score >= 0.7: grade, color = "A CLASS", "#e7e3c4"
elif avg_score >= 0.5: grade, color = "B CLASS", "#888"
else: grade, color = "C CLASS", "#FF4B4B"

with m1:
    st.markdown(f'<div class="metric-container"><p>{res.get("exercise_type")} 횟수</p><div class="grade-badge">{res.get("exercise_count", 0)}회</div></div>', unsafe_allow_html=True)
with m2:
    st.markdown(f'<div class="metric-container"><p>평균 점수</p><div class="grade-badge">{avg_score:.0%}</div></div>', unsafe_allow_html=True)
with m3:
    st.markdown(f'<div class="metric-container"><p>최종 등급</p><div class="grade-badge" style="color:{color};">{grade}</div></div>', unsafe_allow_html=True)

st.divider()

# ---------- 5. Phase 데이터 시각화 ----------
st.markdown('<div class="section-label">Phase별 데이터 분석</div>', unsafe_allow_html=True)

# 차트용 데이터프레임 생성
chart_df = pd.DataFrame({
    "프레임": [fs["frame_idx"] for fs in frame_scores],
    "점수": [fs["score"] for fs in frame_scores],
    "Phase": [fs["phase"] for fs in frame_scores],
})

# 1. 프레임별 점수 차트
st.markdown('<div class="chart-box"><b>📊 프레임별 자세 점수 (Phase 흐름)</b>', unsafe_allow_html=True)
st.line_chart(chart_df, x="프레임", y="점수", color="#e7e3c4")
st.markdown('</div>', unsafe_allow_html=True)

# 2. Phase 분포 및 Phase별 평균 점수 (나란히 배치)
c_left, c_right = st.columns(2)

with c_left:
    st.markdown('<div class="chart-box"><b>⏱️ Phase 분포 (프레임 수)</b>', unsafe_allow_html=True)
    phase_counts = chart_df["Phase"].value_counts()
    st.bar_chart(phase_counts, color="#e7e3c4")
    st.markdown('</div>', unsafe_allow_html=True)

with c_right:
    st.markdown('<div class="chart-box"><b>🎯 Phase별 평균 자세 점수</b>', unsafe_allow_html=True)
    phase_avg_scores = chart_df.groupby("Phase")["점수"].mean()
    st.bar_chart(phase_avg_scores, color="#e7e3c4")
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# ---------- 6. 오류 프레임 브라우저 ----------
if error_frames:
    st.markdown('<div class="section-label">취약 구간 집중 리뷰</div>', unsafe_allow_html=True)
    
    error_options = [f"프레임 {ef['frame_idx']} [{ef['phase']}] - {ef['score']:.0%}" for ef in error_frames]
    selected_idx = st.selectbox("오류가 감지된 프레임을 선택하세요", range(len(error_options)), format_func=lambda i: error_options[i])
    ef = error_frames[selected_idx]
    
    col_img, col_fb = st.columns([1, 1])
    with col_img:
        skel_img = draw_skeleton_on_frame(ef["img_path"], kp_list[ef['frame_idx']]["pts"])
        if skel_img is not None:
            st.image(skel_img, use_container_width=True, caption=f"Error Detail : Frame {ef['frame_idx']}")
    
    with col_fb:
        st.markdown(f'<div class="phase-info-tag">{ef["phase"].upper()} PHASE</div>', unsafe_allow_html=True)
        st.markdown(f"#### 점수: {ef['score']:.0%}")
        for err_msg in ef["errors"]:
            st.error(f"⚠️ {err_msg}")
        
        if "details" in ef and ef["details"]:
            st.markdown("---")
            for k, v in ef["details"].items():
                icon = "✅" if v["status"] == "ok" else "❌"
                st.markdown(f"{icon} **{k}**: {v['value']} <br> <small style='color:#888;'>{v['feedback']}</small>", unsafe_allow_html=True)

st.divider()

# ---------- 7. 전체 프레임 브라우저 (Phase 정보 포함) ----------
# ---------- 7. 전체 프레임 브라우저 (Phase 및 상세 피드백 포함) ----------
st.markdown('<div class="section-label">전체 구간 리뷰</div>', unsafe_allow_html=True)
st.caption("슬라이더를 움직여 각 프레임의 AI 분석 결과와 피드백을 실시간으로 확인하세요.")

f_idx = st.slider("프레임 탐색", 0, res["total_frames"] - 1, 0)

selected_f = kp_list[f_idx]
target_score = next((fs for fs in frame_scores if fs["frame_idx"] == f_idx), None)

# 상단 상태 바 (Phase 및 점수)
if target_score:
    score_val = target_score['score']
    # 점수에 따른 색상 지정
    score_color = "#e7e3c4" if score_val >= 0.7 else "#FF4B4B"
    st.markdown(f"""
        <div style="display: flex; gap: 10px; margin-bottom: 15px;">
            <div class="phase-info-tag">{target_score["phase"].upper()} PHASE</div>
            <div class="phase-info-tag" style="background: {score_color}; color: #1c1c1c;">자세 점수: {score_val:.0%}</div>
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f'<div class="phase-info-tag" style="background:#444; color:#eee;">분석 제외 구간 (READY/FINISH)</div>', unsafe_allow_html=True)

# 메인 프레임 뷰 (원본 | 스켈레톤)
b_col1, b_col2 = st.columns(2)
with b_col1:
    orig_img = cv2.imread(selected_f["img_path"])
    if orig_img is not None:
        st.image(cv2.cvtColor(orig_img, cv2.COLOR_BGR2RGB), use_container_width=True, caption="Original Frame")
with b_col2:
    skel_img = draw_skeleton_on_frame(selected_f["img_path"], selected_f["pts"])
    if skel_img is not None:
        st.image(skel_img, use_container_width=True, caption="Skeleton Visualization")

if target_score:
    st.markdown("##### 피드백")
    if target_score["errors"]:
        for err in target_score["errors"]:
            st.error(f"{err}")
    else:
        st.success("✅ 감지된 자세 오류 없음")
else:
    st.info("운동이 활성화되지 않은 구간입니다. 준비 자세를 완료한 시점부터 피드백이 제공됩니다.")

# ---------- 8. 하단 액션 버튼 ----------
st.markdown("<br><br>", unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    export_data = {"result": "success", "summary": res}
    json_str = json.dumps(export_data, indent=2, ensure_ascii=False)
    st.download_button("📥 JSON 리포트 다운로드", data=json_str, file_name="analysis_report.json", use_container_width=True)
with c2:
    if st.button("🔄 새로운 영상 분석", use_container_width=True):
        st.switch_page("pages/uploadvid.py")
with c3:
    if st.button("🏠 홈으로 이동", use_container_width=True):
        st.switch_page("pages/home.py")

st.markdown('<div style="text-align: center; color: #555; padding: 2rem;">© 2026 AI Pose Coach. All rights reserved.</div>', unsafe_allow_html=True)