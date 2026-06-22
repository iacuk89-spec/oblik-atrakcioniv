import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# Налаштування бази даних
def init_db():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_time TEXT,
            attraction TEXT,
            worker TEXT,
            cash TEXT,
            salary TEXT,
            priz TEXT,
            created_at DATE
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Список користувачів та їхні ролі
USERS = {
    "Рома": "Адмін",
    "Христя": "Працівник",
    "Аня": "Працівник",
    "Лєра": "Працівник",
    "Віка": "Працівник",
    "Ілля": "Помічник"
}

st.set_page_config(page_title="Облік Атракціонів", layout="wide")
st.title("📊 Система обліку робочих змін")

# Авторизація у бічній панелі
user_role = st.sidebar.selectbox("Оберіть своє ім'я:", list(USERS.keys()))
st.sidebar.write(f"**Роль:** {USERS[user_role]}")

# Функції для роботи з базою даних
def get_all_data():
    conn = sqlite3.connect('data.db')
    df = pd.read_sql_query("SELECT id, date_time as 'Дата/Час', attraction as 'Атракціон', worker as 'Працівник', cash as 'Каса', salary as 'З/П', priz as 'Приз', created_at FROM records", conn)
    conn.close()
    return df

def insert_data(date_time, attraction, worker, cash, salary, priz):
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO records (date_time, attraction, worker, cash, salary, priz, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (date_time, attraction, worker, cash, salary, priz, datetime.now().date()))
    conn.commit()
    conn.close()

def delete_data(record_id):
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()

# Створення вкладок
tab1, tab2 = st.tabs(["📝 Внесення даних та Поточна зміна", "🗄️ Архів"])

# Вкладка 1: Внесення нових записів та перегляд за сьогодні
with tab1:
    st.header("Внесення нового запису в таблицю")
    
    with st.form("input_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            date_time = st.text_input("Дата / Час", placeholder="напр. 04.04.2026, 11:00-20:00")
            attraction = st.selectbox("Атракціон", ["Тир", "Дартс"])
        with col2:
            worker = st.selectbox("Працівник", list(USERS.keys()), index=list(USERS.keys()).index(user_role))
            cash = st.text_input("Каса", placeholder="напр. 3510")
        with col3:
            salary = st.text_input("З/П", placeholder="напр. 750")
            priz = st.text_input("Приз", placeholder="напр. 7")
            
        # ОЬов'язково правильна функція тут:
        submit_btn = st.form_submit_button("Зберегти запис у таблицю")
        
    if submit_btn:
        if date_time and attraction and worker:
            insert_data(date_time, attraction, worker, cash, salary, priz)
            st.success("Дані успішно збережено!")
            st.rerun()
        else:
            st.error("Будь ласка, заповніть поле 'Дата / Час'!")

    st.subheader("📋 Записи за сьогоднішню зміну")
    df_all = get_all_data()
    today_str = str(datetime.now().date())
    df_today = df_all[df_all['created_at'] == today_str].drop(columns=['created_at'])
    
    if not df_today.empty:
        st.dataframe(df_today.set_index('id'), use_container_width=True)
        
        st.write("🔧 **Редагування:** Введіть ID рядка з таблиці вище, щоб видалити його:")
        delete_id = st.number_input("ID рядка для видалення", min_value=1, step=1, key="del_today")
        if st.button("Видалити запис"):
            if delete_id in df_today['id'].values or USERS[user_role] == "Адмін":
                delete_data(delete_id)
                st.success(f"Запис №{delete_id} успішно видалено!")
                st.rerun()
            else:
                st.error("Рядок з таким ID не знайдено в сьогоднішній зміні.")
    else:
        st.info("Сьогодні записів ще не було. Внесіть перший запис вище!")

# Вкладка 2: Архів, який автоматично групується по днях
with tab2:
    st.header("🗄️ Архів за днями")
    df_archive = get_all_data()
    
    if not df_archive.empty:
        unique_dates = df_archive['created_at'].unique()
        selected_date = st.selectbox("Оберіть дату для перегляду архіву:", unique_dates)
        
        df_filtered = df_archive[df_archive['created_at'] == selected_date].drop(columns=['created_at'])
        st.write(f"📂 Дані за день: **{selected_date}**")
        st.dataframe(df_filtered.set_index('id'), use_container_width=True)
        
        # Спеціальні функції для Роми
        if USERS[user_role] == "Адмін":
            st.write("⭐ **Панель Адміністратора (Рома):**")
            csv = df_filtered.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 Скачати цю таблицю в Excel (CSV)",
                data=csv,
                file_name=f"zvit_{selected_date}.csv",
                mime='text/csv',
            )
    else:
        st.info("В архіві ще немає збережених днів.")