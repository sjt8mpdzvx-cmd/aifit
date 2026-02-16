"""
AIFit - How to Use Page
Modern Step-by-Step Guide
"""
import streamlit as st

st.set_page_config(page_title="사용 가이드", page_icon="📖", layout="wide")

# Modern CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Page Title */
    .page-title {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(120deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin: 2rem 0;
        animation: fadeIn 0.8s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.3rem;
        color: #666;
        margin-bottom: 3rem;
    }
    
    /* Step Cards */
    .step-card {
        background: white;
        border-radius: 20px;
        padding: 2.5rem;
        margin: 2rem 0;
        box-shadow: 0 10px 40px rgba(0,0,0,0.08);
        border-left: 5px solid #667eea;
        transition: all 0.3s ease;
    }
    
    .step-card:hover {
        transform: translateX(10px);
        box-shadow: 0 15px 50px rgba(102, 126, 234, 0.15);
    }
    
    .step-number {
        display: inline-block;
        width: 60px;
        height: 60px;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        font-size: 2rem;
        font-weight: 800;
        border-radius: 50%;
        text-align: center;
        line-height: 60px;
        margin-bottom: 1rem;
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.3);
    }
    
    .step-title {
        font-size: 2rem;
        font-weight: 700;
        color: #333;
        margin: 1rem 0;
    }
    
    /* Icon Cards */
    .icon-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        color: white;
        height: 100%;
        transition: all 0.3s ease;
    }
    
    .icon-card:hover {
        transform: scale(1.05);
        box-shadow: 0 15px 40px rgba(102, 126, 234, 0.3);
    }
    
    .icon-card .icon {
        font-size: 4rem;
        margin-bottom: 1rem;
    }
    
    /* Info Box */
    .info-box {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
        border-left: 4px solid #667eea;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    
    .info-box h4 {
        color: #667eea;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    /* Checklist */
    .checklist-item {
        padding: 0.8rem;
        margin: 0.5rem 0;
        background: white;
        border-radius: 10px;
        border-left: 3px solid #4CAF50;
        transition: all 0.2s ease;
    }
    
    .checklist-item:hover {
        transform: translateX(5px);
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
    }
    
    .warning-item {
        border-left-color: #ff6b6b;
    }
    
    /* FAQ Accordion */
    .stExpander {
        background: white;
        border-radius: 10px;
        border: none;
        box-shadow: 0 3px 10px rgba(0,0,0,0.05);
        margin: 0.5rem 0;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: white;
        border-radius: 10px 10px 0 0;
        padding: 1rem 2rem;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Page Title
st.markdown('<h1 class="page-title">📖 사용 가이드</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AIFit으로 완벽한 운동 자세를 만들어보세요!</p>', unsafe_allow_html=True)

# Step 1: Video Preparation
st.markdown("""
<div class="step-card">
    <span class="step-number">1</span>
    <h2 class="step-title">📹 영상 준비하기</h2>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("""
    <div class="icon-card">
        <div class="icon">📹</div>
        <h3>촬영 가이드</h3>
        <p style="margin-top: 1rem;">올바른 촬영이<br>정확한 분석의 시작!</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="info-box">
        <h4>✅ 권장 사항</h4>
    </div>
    """, unsafe_allow_html=True)
    
    checklist_good = [
        "전신이 나오도록 촬영",
        "정면 또는 측면 각도 선택",
        "충분한 조명 확보 (자연광 권장)",
        "단순한 배경 사용",
        "운동 시작 전 2-3초 대기",
        "카메라 고정 (삼각대 사용)"
    ]
    
    for item in checklist_good:
        st.markdown(f'<div class="checklist-item">✅ {item}</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="info-box" style="border-left-color: #ff6b6b;">
        <h4>❌ 피해야 할 것</h4>
    </div>
    """, unsafe_allow_html=True)
    
    checklist_bad = [
        "신체 일부가 잘리는 구도",
        "너무 어둡거나 밝은 환경",
        "카메라 심한 흔들림",
        "복잡한 배경 (사람이 많은 곳)"
    ]
    
    for item in checklist_bad:
        st.markdown(f'<div class="checklist-item warning-item">❌ {item}</div>', unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Step 2: Settings
st.markdown("""
<div class="step-card">
    <span class="step-number">2</span>
    <h2 class="step-title">⚙️ 분석 설정하기</h2>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ### 운동 종류 선택
    푸시업 또는 풀업 중 영상과 일치하는 운동을 선택하세요.
    
    ### FPS (Frames Per Second) 설정
    """)
    
    fps_info = {
        "🟢 낮은 FPS (2-5)": "빠른 처리 속도, 일부 동작 누락 가능",
        "🟡 중간 FPS (5-10)": "균형잡힌 선택 ✨ 권장!",
        "🔴 높은 FPS (10-30)": "매우 정확한 분석, 처리 시간 증가"
    }
    
    for title, desc in fps_info.items():
        st.markdown(f"""
        <div class="info-box">
            <h4>{title}</h4>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="icon-card">
        <div class="icon">💡</div>
        <h3>FPS란?</h3>
        <p style="margin-top: 1rem; line-height: 1.6;">
            초당 추출할<br>프레임 수입니다<br><br>
            <strong>예시:</strong><br>
            10fps = 1초당<br>10장의 사진으로 분석
        </p>
        <div style="margin-top: 1.5rem; padding: 1rem; background: rgba(255,255,255,0.2); border-radius: 10px;">
            <strong>권장: 8-10 FPS</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Step 3: Analysis Process
st.markdown("""
<div class="step-card">
    <span class="step-number">3</span>
    <h2 class="step-title">🚀 분석 실행하기</h2>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="icon-card">
        <div class="icon">📤</div>
        <h3>영상 업로드</h3>
        <p style="margin-top: 1rem;">
            MP4, AVI, MOV<br>
            등 다양한 포맷 지원<br>
            최대 500MB
        </p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="icon-card">
        <div class="icon">⏳</div>
        <h3>자동 분석</h3>
        <p style="margin-top: 1rem;">
            AI가 자동으로<br>
            키포인트 추출 및<br>
            자세 평가
        </p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="icon-card">
        <div class="icon">📊</div>
        <h3>결과 확인</h3>
        <p style="margin-top: 1rem;">
            상세한 통계와<br>
            개선 피드백<br>
            즉시 제공
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Step 4: Understanding Results
st.markdown("""
<div class="step-card">
    <span class="step-number">4</span>
    <h2 class="step-title">📈 결과 해석하기</h2>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🔢 운동 횟수", "⭐ 자세 점수", "⚠️ 오류 프레임"])

with tab1:
    st.markdown("""
    ### 운동 횟수 카운팅
    
    <div class="info-box">
        <h4>카운팅 기준</h4>
        <p><strong>푸시업:</strong> 팔 펴짐(top) → 팔 굽힘(bottom) → 팔 펴짐(top)</p>
        <p><strong>풀업:</strong> 매달림(bottom) → 턱 위로(top) → 매달림(bottom)</p>
    </div>
    
    <div class="info-box">
        <h4>Phase 시퀀스</h4>
        <p>• 모든 필수 Phase를 거쳐야 1회로 인정됩니다</p>
        <p>• 불완전한 동작은 카운트되지 않습니다</p>
    </div>
    
    💡 **참고:** 낮은 FPS에서는 일부 횟수가 누락될 수 있습니다.
    """, unsafe_allow_html=True)

with tab2:
    st.markdown("""
    ### 자세 점수 시스템
    
    **점수 범위:** 0% ~ 100%
    """)
    
    scores = [
        ("⭐⭐⭐⭐⭐ 90% 이상", "완벽한 자세!", "#4CAF50"),
        ("⭐⭐⭐⭐ 70-89%", "좋은 자세", "#8BC34A"),
        ("⭐⭐⭐ 50-69%", "개선 필요", "#FFC107"),
        ("⭐⭐ 50% 미만", "자세 수정 권장", "#FF5722")
    ]
    
    for grade, desc, color in scores:
        st.markdown(f"""
        <div class="info-box" style="border-left-color: {color};">
            <h4>{grade}</h4>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **평가 항목 (푸시업):**
        - ✅ 팔 펴짐/굽힘 정도
        - ✅ 등 직선 유지
        - ✅ 손 위치 정확도
        - ✅ 가슴 이동 범위
        """)
    
    with col2:
        st.markdown("""
        **평가 항목 (풀업):**
        - ✅ 어깨 패킹 (Shoulder packing)
        - ✅ 팔꿈치 방향
        - ✅ 고개 자세
        - ✅ 몸 흔들림 제어
        """)

with tab3:
    st.markdown("""
    ### 오류 프레임 분석
    
    <div class="info-box">
        <h4>오류 프레임이란?</h4>
        <p>자세 오류가 감지된 특정 시점으로, 각 프레임별 상세 피드백이 제공됩니다.</p>
    </div>
    
    **피드백 종류:**
    """)
    
    st.markdown("""
    <div class="checklist-item" style="border-left-color: #4CAF50;">
        ✅ <strong>정상:</strong> 해당 항목 완벽히 통과
    </div>
    <div class="checklist-item" style="border-left-color: #FFC107;">
        ⚠️ <strong>주의:</strong> 경미한 오류, 개선 권장
    </div>
    <div class="checklist-item" style="border-left-color: #FF5722;">
        ❌ <strong>오류:</strong> 즉시 수정 필요
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <br>
    <div class="info-box">
        <h4>활용 방법</h4>
        <p>1️⃣ 오류 프레임 선택<br>
        2️⃣ 스켈레톤 이미지로 문제 지점 확인<br>
        3️⃣ 피드백 메시지 읽고 이해하기<br>
        4️⃣ 다음 운동 시 개선 사항 적용</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# FAQ Section
st.markdown("""
<div class="step-card">
    <span class="step-number">?</span>
    <h2 class="step-title">❓ 자주 묻는 질문 (FAQ)</h2>
</div>
""", unsafe_allow_html=True)

with st.expander("Q1. 지원되는 영상 포맷은 무엇인가요?"):
    st.markdown("""
    **지원 포맷:** MP4, AVI, MOV, MKV, WEBM
    
    **권장 포맷:** MP4 (H.264 코덱)
    
    **최대 파일 크기:** 500MB
    
    💡 최적의 분석을 위해 1080p 해상도를 권장합니다.
    """)

with st.expander("Q2. 처리 시간은 얼마나 걸리나요?"):
    st.markdown("""
    영상 길이와 FPS 설정에 따라 다릅니다:
    
    - **30초 영상, 2fps:** 약 10-15초
    - **30초 영상, 10fps:** 약 30-40초  
    - **1분 영상, 10fps:** 약 1-2분
    
    💡 첫 실행 시 AI 모델 로딩으로 추가 시간이 소요될 수 있습니다.
    """)

with st.expander("Q3. 운동 횟수가 실제와 다른데요?"):
    st.markdown("""
    **가능한 원인:**
    
    1. **FPS가 너무 낮음** → 8-10fps 권장
    2. **불완전한 동작** → 전체 동작 범위 수행 필요
    3. **키포인트 감지 실패** → 전신이 나오도록 촬영
    4. **준비 자세 미흡** → 시작 전 2-3초 준비 자세 유지
    
    **해결 방법:**
    - FPS를 높이기 (2fps → 10fps)
    - 카메라와의 거리 조정
    - 조명 환경 개선
    - 배경을 단순하게 설정
    """)

with st.expander("Q4. 정확도를 높이는 방법은?"):
    st.markdown("""
    **촬영 팁:**
    - ✅ 카메라를 삼각대에 고정
    - ✅ 전신이 프레임 안에 들어오도록
    - ✅ 단순한 배경 선택
    - ✅ 충분한 조명 확보
    - ✅ 정면 또는 측면에서 촬영
    
    **설정 팁:**
    - ✅ FPS 8-10 사용 (권장)
    - ✅ 올바른 운동 종류 선택
    - ✅ 안정적인 네트워크 환경
    
    💡 같은 각도와 위치에서 반복 촬영하면 일관된 분석이 가능합니다!
    """)

st.markdown("<br><br>", unsafe_allow_html=True)

# CTA Button
st.markdown("""
<div style="text-align: center; padding: 2rem;">
    <h3 style="color: #667eea; font-size: 2rem; margin-bottom: 1.5rem;">
        준비되셨나요? 🚀
    </h3>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("⚡ 지금 시작하기", type="primary", use_container_width=True):
        st.switch_page("pages/uploadvid.py")