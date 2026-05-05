from database import create_table, connect
from utils import categorize, extract_amount
from ocr import scan_receipt
from datetime import datetime


def add_expense():
    datum = datetime.now().strftime("%Y-%m-%d")
    beschreibung = input("Beschreibung: ")
    betrag = float(input("Betrag: "))

    kategorie = categorize(beschreibung)

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO ausgaben (datum, betrag, kategorie, beschreibung)
    VALUES (?, ?, ?, ?)
    """, (datum, betrag, kategorie, beschreibung))

    conn.commit()
    conn.close()

    print(f"Gespeichert unter Kategorie: {kategorie}")


def scan_and_save():
    path = input("Pfad zum Bild: ")

    text = scan_receipt(path)

    print("\n--- Erkannter Text ---")
    print(text)

    betrag = extract_amount(text)
    print(f"\nErkannter Betrag: {betrag}")

    kategorie = categorize(text)

    datum = datetime.now().strftime("%Y-%m-%d")

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO ausgaben (datum, betrag, kategorie, beschreibung)
    VALUES (?, ?, ?, ?)
    """, (datum, betrag, kategorie, text))

    conn.commit()
    conn.close()

    print(f"\nGespeichert als: {kategorie}")


def show_expenses():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ausgaben")

    for row in cursor.fetchall():
        print(row)

    conn.close()

def show_summary():
    conn = connect()
    cursor = conn.cursor()

    print("\n--- AUSWERTUNG ---\n")

    # Gesamtbetrag
    cursor.execute("SELECT SUM(betrag) FROM ausgaben")
    total = cursor.fetchone()[0]

    print(f"Gesamt Ausgaben: {total if total else 0:.2f} €\n")

    # Nach Kategorien gruppiert
    cursor.execute("""
    SELECT kategorie, SUM(betrag)
    FROM ausgaben
    GROUP BY kategorie
    """)

    rows = cursor.fetchall()

    for kategorie, betrag in rows:
        print(f"{kategorie}: {betrag:.2f} €")

    conn.close()

# ---- START ----
create_table()

while True:
    print("1: Ausgabe hinzufügen")
    print("2: Anzeigen")
    print("3: Kassenzettel scannen")
    print("4: Auswertung")
    print("5: Beenden")

    choice = input("Auswahl: ")

    if choice == "1":
        add_expense()
    elif choice == "2":
        show_expenses()
    elif choice == "3":
        scan_and_save()
    elif choice == "4":
        break
    elif choice == "4":
        show_summary()
    elif choice == "5":
        break