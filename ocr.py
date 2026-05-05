import pytesseract
from PIL import Image

def scan_receipt(image_path):
    try:
        image = Image.open(image_path)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        print("Fehler beim Scannen:", e)
        return ""
    