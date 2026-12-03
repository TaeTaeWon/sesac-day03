from __future__ import annotations

import calendar
import sqlite3
from datetime import date
from pathlib import Path

import streamlit as st


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "todos.db"
WEEKDAYS_KO = ("월", "화", "수", "목", "금", "토", "일")


def connect_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_db() -> None:
    with connect_db() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )


def fetch_todos() -> list[sqlite3.Row]:
    with connect_db() as connection:
        return list(connection.execute("SELECT * FROM todos ORDER BY id"))


def set_completed(todo_id: int, completed: bool) -> None:
    with connect_db() as connection:
        connection.execute(
            "UPDATE todos SET completed = ? WHERE id = ?",
            (int(completed), todo_id),
        )


def change_completed(todo_id: int) -> None:
    set_completed(todo_id, st.session_state[f"completed_{todo_id}"])


def select_date(day: date) -> None:
    st.session_state.selected_date = day
    st.session_state.add_due_date = day


def change_month(delta: int) -> None:
    current = st.session_state.display_month
    month_number = current.month - 1 + delta
    year = current.year + month_number // 12
    month = month_number % 12 + 1
    st.session_state.display_month = date(year, month, 1)


def select_today() -> None:
    today = date.today()
    st.session_state.selected_date = today
    st.session_state.display_month = today.replace(day=1)
    st.session_state.add_due_date = today


def add_todo() -> None:
    title = st.session_state.get("new_title", "").strip()
    if not title:
        st.session_state.add_error = True
        return
    due_date = st.session_state.add_due_date
    with connect_db() as connection:
        connection.execute(
            "INSERT INTO todos (title, due_date) VALUES (?, ?)",
            (title, due_date.isoformat()),
        )
    st.session_state.selected_date = due_date
    st.session_state.display_month = due_date.replace(day=1)
    st.session_state.new_title = ""
    st.session_state.add_error = False


def open_edit(todo_id: int, title: str, due_date: str) -> None:
    st.session_state.dialog = "edit"
    st.session_state.dialog_todo_id = todo_id
    st.session_state.edit_loaded_id = None
    st.session_state.edit_title_value = title
    st.session_state.edit_date_value = date.fromisoformat(due_date)


def open_delete(todo_id: int, title: str) -> None:
    st.session_state.dialog = "delete"
    st.session_state.dialog_todo_id = todo_id
    st.session_state.delete_title = title


@st.dialog("할 일 수정")
def edit_dialog(todo_id: int) -> None:
    if st.session_state.edit_loaded_id != todo_id:
        st.session_state.edit_title = st.session_state.edit_title_value
        st.session_state.edit_due_date = st.session_state.edit_date_value
        st.session_state.edit_loaded_id = todo_id

    with st.form("edit_todo_form"):
        title = st.text_input("할 일 제목", key="edit_title")
        due_date = st.date_input("마감 날짜", key="edit_due_date")
        save_col, cancel_col = st.columns(2)
        save = save_col.form_submit_button("저장", use_container_width=True)
        cancel = cancel_col.form_submit_button("취소", use_container_width=True)

    if save:
        clean_title = title.strip()
        if not clean_title:
            st.warning("할 일 제목을 적어 주세요.")
        else:
            with connect_db() as connection:
                connection.execute(
                    "UPDATE todos SET title = ?, due_date = ? WHERE id = ?",
                    (clean_title, due_date.isoformat(), todo_id),
                )
            st.session_state.selected_date = due_date
            st.session_state.display_month = due_date.replace(day=1)
            st.session_state.dialog = None
            st.rerun()
    if cancel:
        st.session_state.dialog = None
        st.rerun()


@st.dialog("할 일 삭제")
def delete_dialog(todo_id: int) -> None:
    st.write("이 할 일을 삭제할까요?")
    st.markdown(f'<div class="dialog-title">{st.session_state.delete_title}</div>', unsafe_allow_html=True)
    delete_col, cancel_col = st.columns(2)
    if delete_col.button("삭제", type="primary", use_container_width=True):
        with connect_db() as connection:
            connection.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        st.session_state.dialog = None
        st.rerun()
    if cancel_col.button("취소", use_container_width=True):
        st.session_state.dialog = None
        st.rerun()


def render_calendar(month: date, selected: date, todos: list[sqlite3.Row]) -> None:
    counts: dict[date, int] = {}
    for todo in todos:
        day = date.fromisoformat(todo["due_date"])
        counts[day] = counts.get(day, 0) + 1

    weekdays = ("일", "월", "화", "수", "목", "금", "토")
    header = st.columns(7)
    for column, weekday in zip(header, weekdays):
        column.markdown(f'<div class="weekday">{weekday}</div>', unsafe_allow_html=True)

    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(month.year, month.month)
    today = date.today()
    for week_number, week in enumerate(weeks):
        columns = st.columns(7)
        for weekday_index, (column, day_number) in enumerate(zip(columns, week)):
            if day_number == 0:
                column.markdown('<div class="empty-day"></div>', unsafe_allow_html=True)
                continue
            day = date(month.year, month.month, day_number)
            labels = [str(day_number)]
            if day == today:
                labels.append("오늘")
            if counts.get(day):
                labels.append(f"{counts[day]}개")
            key = f"calendar_{month.year}_{month.month}_{week_number}_{weekday_index}"
            column.button(
                "\n".join(labels),
                key=key,
                type="primary" if day == selected else "secondary",
                use_container_width=True,
                on_click=select_date,
                args=(day,),
            )


def render_task_list(selected: date, todos: list[sqlite3.Row]) -> None:
    weekdays = WEEKDAYS_KO[selected.weekday()]
    st.subheader(f"{selected.month}월 {selected.day}일({weekdays}) 할 일")
    day_todos = [todo for todo in todos if todo["due_date"] == selected.isoformat()]
    completed_count = sum(todo["completed"] for todo in day_todos)
    st.write(f"완료 {completed_count}개 / 전체 {len(day_todos)}개")
    view = st.radio("보기", ("전체", "진행 중", "완료"), horizontal=True)

    if not day_todos:
        st.info("이 날짜에는 할 일이 없습니다.")
        return

    visible = [
        todo
        for todo in day_todos
        if view == "전체"
        or (view == "진행 중" and not todo["completed"])
        or (view == "완료" and todo["completed"])
    ]
    if not visible:
        st.info("진행 중인 할 일이 없습니다." if view == "진행 중" else "완료한 할 일이 없습니다.")
        return

    for todo in visible:
        todo_id = todo["id"]
        checkbox_key = f"completed_{todo_id}"
        st.session_state.setdefault(checkbox_key, bool(todo["completed"]))
        check_col, title_col, edit_col, delete_col = st.columns([0.55, 5.2, 1.15, 1.15])
        check_col.checkbox(
            "완료",
            key=checkbox_key,
            label_visibility="collapsed",
            on_change=change_completed,
            args=(todo_id,),
        )
        safe_title = (todo["title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        title_style = "completed-title" if todo["completed"] else "task-title"
        title_col.markdown(f'<div class="{title_style}">{safe_title}</div>', unsafe_allow_html=True)
        edit_col.button(
            "수정",
            key=f"edit_{todo_id}",
            use_container_width=True,
            on_click=open_edit,
            args=(todo_id, todo["title"], todo["due_date"]),
        )
        delete_col.button(
            "삭제",
            key=f"delete_{todo_id}",
            use_container_width=True,
            on_click=open_delete,
            args=(todo_id, todo["title"]),
        )


st.set_page_config(page_title="할 일", page_icon="🗓️", layout="wide")
st.markdown(
    """<style>
    .stApp { background: #fff; color: #222; }
    [data-testid="stHeader"] { background: #fff; }
    .weekday { text-align: center; font-weight: 700; padding: .35rem 0; }
    .empty-day { min-height: 5.15rem; }
    div[data-testid="stButton"] > button {
      white-space: pre-wrap; min-height: 5.15rem; height: auto; line-height: 1.4;
      padding: .5rem .2rem; overflow: visible; word-break: keep-all;
    }
    .task-title { white-space: normal; overflow-wrap: anywhere; padding: .45rem 0; }
    .completed-title { white-space: normal; overflow-wrap: anywhere; padding: .45rem 0;
      color: #888; text-decoration: line-through; }
    .dialog-title { overflow-wrap: anywhere; white-space: pre-wrap; padding: .5rem 0 1rem; }
    </style>""",
    unsafe_allow_html=True,
)

initialize_db()
today = date.today()
st.session_state.setdefault("selected_date", today)
st.session_state.setdefault("display_month", today.replace(day=1))
st.session_state.setdefault("add_due_date", st.session_state.selected_date)
st.session_state.setdefault("new_title", "")
st.session_state.setdefault("add_error", False)
st.session_state.setdefault("dialog", None)

st.title("할 일")
title_col, due_col, add_col = st.columns([6, 2.3, 1.15])
with title_col:
    st.text_input("할 일 제목", key="new_title", placeholder="예: 3일차 실습 자료 미리 읽기")
with due_col:
    st.date_input("마감 날짜", key="add_due_date")
with add_col:
    st.markdown("<div style='height:1.85rem'></div>", unsafe_allow_html=True)
    st.button("추가", type="primary", use_container_width=True, on_click=add_todo)
if st.session_state.add_error:
    st.warning("할 일 제목을 적어 주세요.")

todos = fetch_todos()
left, right = st.columns([1.35, 1])
with left:
    previous_col, month_col, next_col, today_col = st.columns([1.1, 1.3, 1.1, .7])
    previous_col.button("‹ 이전 달", use_container_width=True, on_click=change_month, args=(-1,))
    month_col.markdown(
        f'<div class="weekday" style="font-size:1.45rem;padding:.2rem">{st.session_state.display_month.year}년 {st.session_state.display_month.month}월</div>',
        unsafe_allow_html=True,
    )
    next_col.button("다음 달 ›", use_container_width=True, on_click=change_month, args=(1,))
    today_col.button("오늘", use_container_width=True, on_click=select_today)
    render_calendar(st.session_state.display_month, st.session_state.selected_date, todos)
with right:
    render_task_list(st.session_state.selected_date, todos)

if st.session_state.dialog == "edit":
    edit_dialog(st.session_state.dialog_todo_id)
elif st.session_state.dialog == "delete":
    delete_dialog(st.session_state.dialog_todo_id)
