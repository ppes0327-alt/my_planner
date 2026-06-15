import streamlit as st
from datetime import datetime, timedelta

# ───────────────────────────────────────────
# 페이지 기본 설정
# ───────────────────────────────────────────
st.set_page_config(page_title="하루 루틴 플래너", page_icon="⏰", layout="centered")

st.title("⏰ 나만의 하루 루틴 플래너")
st.caption("기상 시간과 할 일만 입력하면 시간표를 자동으로 만들어드려요!")

st.divider()

# ───────────────────────────────────────────
# 사용자 입력
# ───────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    start_time = st.time_input(
        "🌅 기상 시간",
        value=datetime.strptime("07:00", "%H:%M").time()
    )

with col2:
    end_time = st.time_input(
        "🌙 취침 시간",
        value=datetime.strptime("23:00", "%H:%M").time()
    )

activities = st.text_area(
    "📝 할 일 목록 (한 줄에 하나씩 입력)",
    value="아침 식사\n학교 공부\n점심 식사\n운동\n저녁 식사\n자유 시간",
    height=160
)

break_interval = st.slider(
    "☕ 몇 분마다 휴식을 넣을까요?",
    min_value=30,
    max_value=120,
    value=60,
    step=10
)

st.divider()

# ───────────────────────────────────────────
# 시간표 자동 생성 함수
# ───────────────────────────────────────────
def generate_schedule(start, end, tasks_text, break_every):
    schedule = []

    current = datetime.combine(datetime.today(), start)
    end_dt  = datetime.combine(datetime.today(), end)

    if end_dt <= current:
        end_dt += timedelta(days=1)

    total_minutes = int((end_dt - current).total_seconds() / 60)
    task_list = [t.strip() for t in tasks_text.split("\n") if t.strip()]

    if not task_list:
        return []

    slot = total_minutes // len(task_list)

    for task in task_list:
        end_slot = current + timedelta(minutes=slot)

        if end_slot > end_dt:
            end_slot = end_dt

        schedule.append({
            "시작": current.strftime("%H:%M"),
            "종료": end_slot.strftime("%H:%M"),
            "활동": task,
            "휴식": False
        })
        current = end_slot

        if slot >= break_every and current < end_dt:
            rest_end = current + timedelta(minutes=10)

            if rest_end > end_dt:
                rest_end = end_dt

            schedule.append({
                "시작": current.strftime("%H:%M"),
                "종료": rest_end.strftime("%H:%M"),
                "활동": "☕ 휴식",
                "휴식": True
            })
            current = rest_end

    return schedule


# ───────────────────────────────────────────
# 시간표 생성 버튼
# ───────────────────────────────────────────
if st.button("📅 시간표 생성하기", use_container_width=True, type="primary"):
    task_list = [t.strip() for t in activities.split("\n") if t.strip()]

    if not task_list:
        st.error("❗ 할 일 목록을 한 가지 이상 입력해주세요.")
    else:
        # ✅ 시간표를 session_state에 저장 (새로고침해도 유지)
        st.session_state["schedule"] = generate_schedule(start_time, end_time, activities, break_interval)
        # ✅ 새 시간표 생성 시 체크 상태 초기화
        st.session_state["checks"] = {}

# ───────────────────────────────────────────
# 시간표 출력 (session_state에 저장된 결과 사용)
# ───────────────────────────────────────────
if "schedule" in st.session_state and st.session_state["schedule"]:
    result = st.session_state["schedule"]

    # checks 딕셔너리 없으면 초기화
    if "checks" not in st.session_state:
        st.session_state["checks"] = {}

    st.subheader("📋 오늘의 시간표")

    done_count = 0
    total_count = 0

    for i, item in enumerate(result):

        # ── if 조건문: 휴식 항목은 체크 없이 표시 ──
        if item["휴식"]:
            st.markdown(
                f"&nbsp;&nbsp;&nbsp;&nbsp;`{item['시작']} ~ {item['종료']}`&nbsp;&nbsp; {item['활동']}"
            )
        else:
            total_count += 1
            key = f"task_{i}"

            # ✅ 이전 체크 상태를 session_state에서 불러옴
            prev = st.session_state["checks"].get(key, False)
            checked = st.checkbox(
                f"{item['시작']} ~ {item['종료']}  |  {item['활동']}",
                value=prev,
                key=key
            )

            # ✅ 체크 상태를 session_state에 저장
            st.session_state["checks"][key] = checked

            if checked:
                done_count += 1

    st.divider()

    if total_count > 0:
        rate = done_count / total_count
        st.progress(rate)

        # ── if/elif/else 조건문: 달성률에 따라 메시지 변경 ──
        if rate == 1.0:
            st.success(f"🎉 달성률: {int(rate * 100)}%  —  오늘 하루 완벽해요!")
        elif rate >= 0.5:
            st.info(f"💪 달성률: {int(rate * 100)}%  —  절반 이상 완료! 조금만 더!")
        else:
            st.warning(f"📌 달성률: {int(rate * 100)}%  —  아직 할 일이 많아요, 파이팅!")
