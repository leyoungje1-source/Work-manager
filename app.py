import streamlit as st
import json
import pandas as pd
from pathlib import Path
from datetime import date, datetime

st.set_page_config(
    page_title="수행평가 매니저",
    page_icon="📚",
    layout="wide"
)

DATA_FILE = Path("tasks.json")

if not DATA_FILE.exists():
    DATA_FILE.write_text("[]", encoding="utf-8")

with open(DATA_FILE, "r", encoding="utf-8") as f:
    tasks = json.load(f)

st.markdown("""
<style>
.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    margin-bottom: 15px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}
</style>
""", unsafe_allow_html=True)

st.title("📚 수행평가 매니저")

menu = st.sidebar.radio(
    "메뉴 선택",
    ["🏠 홈", "➕ 수행평가 추가", "📊 통계"]
)

if menu == "🏠 홈":
    st.header("🏠 수행평가 현황")

    if not tasks:
        st.warning("등록된 수행평가가 없습니다.")
    else:
        for task in tasks:
            deadline = datetime.strptime(
                task["deadline"],
                "%Y-%m-%d"
            ).date()

            remaining_days = (
                deadline - date.today()
            ).days

            available_time = max(
                remaining_days,
                1
            ) * task["daily_hours"]

            if task["expected_hours"] > available_time:
                risk = "🔴 높음"
            elif task["expected_hours"] > available_time * 0.7:
                risk = "🟡 보통"
            else:
                risk = "🟢 낮음"

            st.markdown(
                f"""
                <div class="card">
                <h3>📖 {task["task_name"]}</h3>
                <p><b>과목</b> : {task["subject"]}</p>
                <p><b>D-Day</b> : D-{remaining_days}</p>
                <p><b>위험도</b> : {risk}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.progress(task["progress"] / 100)

elif menu == "➕ 수행평가 추가":
    st.header("➕ 수행평가 추가")

    subject = st.selectbox(
        "과목",
        ["국어", "수학", "영어", "과학", "사회", "기타"]
    )

    task_name = st.text_input("수행평가 이름")

    deadline = st.date_input(
        "마감일",
        min_value=date.today()
    )

    expected_hours = st.slider(
        "예상 준비 시간",
        1, 20, 5
    )

    daily_hours = st.slider(
        "하루 공부 가능 시간",
        1, 10, 2
    )

    progress = st.slider(
        "진행률",
        0, 100, 0
    )

    if st.button("저장"):
        tasks.append({
            "subject": subject,
            "task_name": task_name,
            "deadline": str(deadline),
            "expected_hours": expected_hours,
            "daily_hours": daily_hours,
            "progress": progress
        })

        DATA_FILE.write_text(
            json.dumps(tasks, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

        st.success("저장 완료!")

elif menu == "📊 통계":
    st.header("📊 통계")

    if not tasks:
        st.warning("데이터가 없습니다.")
    else:
        df = pd.DataFrame(tasks)

        st.subheader("과목별 수행 개수")
        st.bar_chart(df["subject"].value_counts())

        st.subheader("전체 데이터")
        st.dataframe(df, use_container_width=True)
