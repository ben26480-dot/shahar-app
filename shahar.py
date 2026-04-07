import streamlit as st
import pandas as pd
from datetime import datetime
import os

# הגדרת קובץ שמירת הנתונים
DATA_FILE = "shahar_data.csv"

def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=["תאריך", "שעה", "סוג דיווח", "פירוט"])

def save_data(date, time, report_type, details):
    df = load_data()
    new_row = {"תאריך": date, "שעה": time, "סוג דיווח": report_type, "פירוט": details}
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

# --- עיצוב ופחחות (CSS) ---
st.set_page_config(page_title="מעקב שחר", page_icon="👶", layout="centered")

st.markdown("""
    <style>
    /* עיצוב כפתור אוכל - כתום */
    div.stButton > button:first-child {
        background-color: #FF8C00;
        color: white;
        height: 80px;
        font-size: 24px;
        border-radius: 15px;
        border: none;
        font-weight: bold;
    }
    /* עיצוב כפתור שינה - סגול כחול */
    div.stButton > button:last-child {
        background-color: #6A5ACD;
        color: white;
        height: 80px;
        font-size: 24px;
        border-radius: 15px;
        border: none;
        font-weight: bold;
    }
    /* שינוי צבע הטאבים */
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 18px;
        font-weight: bold;
    }
    /* העלמת תפריטים של המערכת */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# כותרת האפליקציה
st.markdown("<h1 style='text-align: center; color: #333;'>👶 המעקב של שחר</h1>", unsafe_allow_html=True)

now = datetime.now()
today_str = now.strftime('%d/%m/%Y')

tab1, tab2 = st.tabs(["🏠 מסך ראשי", "📊 היסטוריה"])

# --- לשונית 1: מסך ראשי ---
with tab1:
    st.markdown(f"<p style='text-align: center; font-size: 20px;'>{today_str}</p>", unsafe_allow_html=True)

    if 'active_form' not in st.session_state:
        st.session_state.active_form = None

    # כפתורים גדולים וצבעוניים
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🍼\nכמה אכלתי?", use_container_width=True):
            st.session_state.active_form = 'eat'
    with col2:
        if st.button("🌙\nכמה ישנתי?", use_container_width=True):
            st.session_state.active_form = 'sleep'

    st.divider()

    # --- טופס אכילה ---
    if st.session_state.active_form == 'eat':
        st.markdown("### 🍼 מה אכלתי עכשיו?")
        meal_time = st.time_input("שעה", now.time())
        meal_type = st.selectbox("סוג ארוחה", ["בוקר", "צהריים", "ערב", "נשנוש", "בקבוק"])
        food_desc = st.text_input("מה אכלתי?")
        amount = st.select_slider("כמות", options=["בקושי", "חלקית", "הכל"])
        
        c1, c2 = st.columns(2)
        if c1.button("שמור ✅", key="save_eat"):
            details = f"{meal_type}: {food_desc} ({amount})"
            save_data(today_str, meal_time.strftime('%H:%M'), "אכילה", details)
            st.session_state.active_form = None
            st.rerun()
        if c2.button("ביטול ❌", key="cancel_eat"):
            st.session_state.active_form = None
            st.rerun()

    # --- טופס שינה ---
    elif st.session_state.active_form == 'sleep':
        st.markdown("### 🌙 איך ישנתי?")
        sleep_type = st.selectbox("סוג שינה", ["שנת לילה", "שנת צהריים", "נמנום"])
        start_time = st.time_input("מתי נרדמתי?", now.time())
        end_time = st.time_input("מתי התעוררתי?", now.time())
        
        had_bottle = st.checkbox("אכלתי בקבוק בשינה")
        ml_amount = 0
        if had_bottle:
            ml_amount = st.number_input("כמה מ\"ל?", min_value=0, max_value=400, value=180)
        
        c3, c4 = st.columns(2)
        if c3.button("שמור ✅", key="save_sleep"):
            fmt = '%H:%M'
            tdelta = datetime.strptime(end_time.strftime(fmt), fmt) - datetime.strptime(start_time.strftime(fmt), fmt)
            hours = round(tdelta.total_seconds() / 3600, 1)
            if hours < 0: hours += 24
            
            bottle_text = f" + בקבוק {ml_amount} מ\"ל" if had_bottle else ""
            details = f"{sleep_type}: {hours} שעות {bottle_text}"
            
            save_data(today_str, end_time.strftime('%H:%M'), "שינה", details)
            st.session_state.active_form = None
            st.rerun()
        if c4.button("ביטול ❌", key="cancel_sleep"):
            st.session_state.active_form = None
            st.rerun()

    # פעילות אחרונה בעיצוב נקי
    st.markdown("### 🕒 פעילות אחרונה")
    df = load_data()
    if not df.empty:
        df_today = df[df["תאריך"] == today_str]
        if not df_today.empty:
            for index, row in df_today.tail(5).iloc[::-1].iterrows():
                icon = "🍼" if row["סוג דיווח"] == "אכילה" else "🌙"
                st.info(f"**{row['שעה']}** | {icon} {row['פירוט']}")
        else:
            st.write("אין עדיין נתונים להיום.")

# --- לשונית 2: היסטוריה ---
with tab2:
    st.subheader("📊 היסטוריה וסטטיסטיקה")
    df = load_data()
    if not df.empty:
        dates = df["תאריך"].unique()
        selected_date = st.selectbox("בחר יום:", reversed(dates))
        df_selected = df[df["תאריך"] == selected_date]
        
        col_a, col_b = st.columns(2)
        col_a.metric("ארוחות", len(df_selected[df_selected["סוג דיווח"] == "אכילה"]))
        col_b.metric("שינות", len(df_selected[df_selected["סוג דיווח"] == "שינה"]))
        
        st.divider()
        for index, row in df_selected.iloc[::-1].iterrows():
            st.write(f"**{row['שעה']}** | {row['פירוט']}")