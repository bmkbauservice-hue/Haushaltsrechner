import streamlit as st
import sqlite3
import matplotlib.pyplot as plt
from ocr import scan_receipt
from utils import categorize, extract_amount
from database import connect
from datetime import datetime
from PIL import Image

# 🎨 Page Setup
st.set_page_config(
    page_title="Haushalt",
    layout="centered"   # 🔥 statt "wide"
)

st.markdown("""
    <style>
    .block-container {
        max-width: 420px;
        padding-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# 📊 DB Funktionen
def get_data(monat=None):
    conn = sqlite3.connect("haushalt.db")
    cursor = conn.cursor()

    if monat:
        cursor.execute("""
        SELECT kategorie, SUM(betrag)
        FROM ausgaben
        WHERE strftime('%Y-%m', datum) = ?
        GROUP BY kategorie
        """, (monat,))
    else:
        cursor.execute("""
        SELECT kategorie, SUM(betrag)
        FROM ausgaben
        GROUP BY kategorie
        """)

    data = cursor.fetchall()
    conn.close()
    return data


def get_monthly_totals():
    conn = sqlite3.connect("haushalt.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT strftime('%Y-%m', datum), SUM(betrag)
    FROM ausgaben
    GROUP BY strftime('%Y-%m', datum)
    ORDER BY strftime('%Y-%m', datum)
    """)

    data = cursor.fetchall()
    conn.close()
    return data


# 🎨 Card Design
def card(title, value, color):
    st.markdown(f"""
        <div style="
            background: linear-gradient(145deg, #1c1f26, #11141a);
            padding:20px;
            border-radius:20px;
            margin-bottom:15px;
            border-left: 5px solid {color};
        ">
            <div style="color:#aaa;">{title}</div>
            <div style="color:white; font-size:22px;">{value}</div>
        </div>
    """, unsafe_allow_html=True)


# 🏁 UI
st.title("💰 Haushalts-Dashboard")

tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "📸 Upload", "📈 Trend"])

# ======================
# 📊 DASHBOARD TAB
# ======================
with tab1:

    st.subheader("📅 Monatsauswahl")

    monat = st.selectbox(
        "Monat wählen",
        ["Alle", "2026-01", "2026-02", "2026-03", "2026-04"]
    )

    data = get_data(None if monat == "Alle" else monat)

    # KPI Berechnung
    total = sum(row[1] for row in data) if data else 0

    fixkosten = ["Miete", "Strom", "Internet", "Versicherung"]
    fix_sum = sum(b for k, b in data if k in fixkosten) if data else 0
    var_sum = total - fix_sum

    # KPI Karten
    col1, col2, col3 = st.columns(3)

    card("💰 Gesamt", f"{total:.2f} €", "#4fc3f7")
    card("🏠 Fixkosten", f"{fix_sum:.2f} €", "#ff9800")
    card("🛒 Variabel", f"{var_sum:.2f} €", "#00c853")

    if data:
        kategorien = [row[0] for row in data]
        betraege = [row[1] for row in data]

        farben = {
    "Lebensmittel": "#4caf50",
    "Versicherung": "#2196f3",
    "Tabak": "#f44336",
    "Miete": "#ff9800",
    "Strom": "#ffeb3b",
    "Internet": "#9c27b0",
    "Einnahmen": "#00c853",
    "Urlaub": "#00bcd4",
    "Sonstiges": "#1c1f26"
}

        color_list = [farben.get(k, "#1c1f26") for k in kategorien]

        col_left, col_right = st.columns([3, 1])

        # 📊 Chart
        with col_left:
            fig, ax = plt.subplots(facecolor='#0e1117')
            ax.set_facecolor('#0e1117')

        ax.bar(kategorien, betraege, color=color_list, width=0.4)

        ax.tick_params(colors='#4fc3f7')  # 🔵 hellblau
        ax.set_ylabel("Euro", color='#4fc3f7')

# Grid leicht sichtbar
        ax.grid(color='gray', linestyle='--', linewidth=0.3, alpha=0.3)

# Rahmen weg
    for spine in ax.spines.values():
        spine.set_visible(False)

st.pyplot(fig)

# 📋 Details
st.subheader("📋 Details")

for k, b in data:
    st.markdown(f"**{k}** — {b:.2f} €")

# 📊 Budget
st.subheader("📊 Budget")

budget_input = st.text_input("Monatsbudget (€)", "")

try:
    budget = float(budget_input.replace(",", "."))
except:
    budget = 0

if total > budget:
    st.error("⚠️ Budget überschritten!")
else:
    st.success("✅ Alles im Budget")


# ======================
# 📸 UPLOAD TAB
# ======================
selected_category = None

with tab2:

    st.subheader("📸 Kassenzettel hochladen")

    uploaded_file = st.file_uploader("Bild auswählen", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, use_container_width=True)

    image_path = "temp.jpg"
    image.save(image_path)

    text = scan_receipt(image_path)
    st.text(text)

    betrag = extract_amount(text)

    if selected_category:
        kategorie = selected_category
    else:
        kategorie = categorize(text)

    # 👉 auch speichern hier rein!
    if st.button("Speichern"):
        conn = connect()
        cursor = conn.cursor()

        datum = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("""
        INSERT INTO ausgaben (datum, betrag, kategorie, beschreibung)
        VALUES (?, ?, ?, ?)
        """, (datum, betrag, kategorie, text))

        conn.commit()
        conn.close()

        st.success("Gespeichert!")

        st.subheader("➕ Schnell hinzufügen")

col1, col2, col3 = st.columns(3)

if col1.button("🛒 Einkauf"):
    kategorie = "Lebensmittel"

if col2.button("🏖️ Urlaub"):
    kategorie = "Urlaub"

if col3.button("💰 Einnahme"):
    kategorie = "Einnahmen"



# ======================
# 📈 TREND TAB
# ======================
with tab3:

    st.subheader("📈 Ausgaben-Trend")

    trend_data = get_monthly_totals()

    if trend_data:
        monate = [row[0] for row in trend_data]
        werte = [row[1] for row in trend_data]

        fig2, ax2 = plt.subplots(facecolor='#0e1117')
        ax2.set_facecolor('#0e1117')

        ax2.plot(monate, werte, marker="o", color="#ff4b4b")

        ax2.tick_params(colors='white')

        for spine in ax2.spines.values():
            spine.set_visible(False)

        st.pyplot(fig2)
    else:
        st.write("Noch keine Daten vorhanden")