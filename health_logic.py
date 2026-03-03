import json
import os
from datetime import datetime

import pdfplumber
import pytesseract
from PIL import Image
from googletrans import Translator

# ------------- CONSTANTS -------------

# Update this if your Tesseract path is different
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

HISTORY_FILE = "reports_history.json"
USER_PROFILE_FILE = "user_profile.json"
AUDIO_DIR = "audio"

os.makedirs(AUDIO_DIR, exist_ok=True)
pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

translator = Translator()

# This is used in UI to show language choices
LANG_OPTIONS = {
    "English": "en",
    "Hindi": "hi",
    "Hinglish": "en",   # analysis stays English, but messages can be Hinglish
}

# ------------- JSON HELPERS -------------

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def load_user_profile():
    if not os.path.exists(USER_PROFILE_FILE):
        return {}
    try:
        with open(USER_PROFILE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_user_profile(profile):
    with open(USER_PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)


# ------------- OCR HELPERS -------------

def extract_text_from_pdf(path: str) -> str:
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text


def extract_text_from_image(path: str) -> str:
    img = Image.open(path)
    return pytesseract.image_to_string(img)


# ------------- PARSING -------------

def _first_number(tokens):
    for part in tokens:
        part = part.replace(",", ".")
        try:
            return float(part)
        except ValueError:
            continue
    return None


def parse_values_from_text(text: str):
    """
    Try to detect values for:
      - hemoglobin
      - fasting_sugar
      - cholesterol
      - hba1c
      - estimated average glucose (eag)
    from raw OCR text (PDF / image).
    """
    hb = None
    sugar = None
    chol = None
    hba1c = None
    eag = None

    for line in text.splitlines():
        l = line.lower()
        tokens = l.replace(":", " ").split()

        # Hemoglobin
        if ("hemoglobin" in l or "hb " in l or l.strip().startswith("hb")) and hb is None:
            hb = _first_number(tokens)

        # Fasting sugar / glucose
        if (("fasting" in l and ("sugar" in l or "glucose" in l)) or "fbs" in l) and sugar is None:
            sugar = _first_number(tokens)

        # Total cholesterol
        if "cholesterol" in l and "total" in l and chol is None:
            chol = _first_number(tokens)

        # HbA1c
        if ("hba1c" in l or "hba1c %" in l or "hba1c%" in l) and hba1c is None:
            hba1c = _first_number(tokens)

        # Estimated Average Glucose (eAG)
        if ("estimated average glucose" in l or "eag" in l) and eag is None:
            eag = _first_number(tokens)

    return {
        "hemoglobin": hb,
        "fasting_sugar": sugar,
        "cholesterol": chol,
        "hba1c": hba1c,
        "eag": eag,
    }


# ------------- ANALYSIS -------------

def analyze_values(values):
    """
    English medical-style explanation for all supported parameters.

    Hb:
      <11   : low
      11-12 : borderline low
      12-15 : normal
      >15   : high

    Fasting sugar:
      <100      : normal
      100-125   : pre-diabetes
      >=126     : diabetes

    Total cholesterol:
      <200      : desirable
      200-239   : borderline high
      >=240     : high

    HbA1c:
      <5.7      : normal
      5.7-6.4   : pre-diabetes
      >=6.5     : diabetes

    eAG (approx):
      <117      : normal-ish
      117-152   : pre-diabetes trend
      >152      : diabetes trend
    """
    hb = values.get("hemoglobin")
    fs = values.get("fasting_sugar")
    chol = values.get("cholesterol")
    hba1c = values.get("hba1c")
    eag = values.get("eag")

    lines = []

    # Hemoglobin
    if hb is not None:
        if hb < 11:
            lines.append(
                f"Hemoglobin {hb:.1f} g/dL is very low and suggests a high risk of anaemia."
            )
        elif hb < 12:
            lines.append(
                f"Hemoglobin {hb:.1f} g/dL is slightly below normal, which may cause tiredness or weakness."
            )
        elif hb <= 15:
            lines.append(
                f"Hemoglobin {hb:.1f} g/dL is within a normal, healthy range."
            )
        else:
            lines.append(
                f"Hemoglobin {hb:.1f} g/dL is higher than usual; dehydration or other causes should be discussed with a doctor."
            )
    else:
        lines.append("Hemoglobin value could not be clearly found in the report.")

    # Fasting sugar
    if fs is not None:
        if fs >= 126:
            lines.append(
                f"Fasting sugar {fs:.1f} mg/dL falls in the diabetes range; medical consultation is strongly recommended."
            )
        elif fs >= 100:
            lines.append(
                f"Fasting sugar {fs:.1f} mg/dL is in the pre-diabetes range; lifestyle changes are very important."
            )
        else:
            lines.append(
                f"Fasting sugar {fs:.1f} mg/dL is within the normal range."
            )
    else:
        lines.append("Fasting sugar value could not be clearly found in the report.")

    # Cholesterol
    if chol is not None:
        if chol >= 240:
            lines.append(
                f"Total cholesterol {chol:.1f} mg/dL is high and increases the risk of heart disease."
            )
        elif chol >= 200:
            lines.append(
                f"Total cholesterol {chol:.1f} mg/dL is borderline high; diet and exercise need attention."
            )
        else:
            lines.append(
                f"Total cholesterol {chol:.1f} mg/dL is in the desirable range."
            )
    else:
        lines.append("Total cholesterol value could not be clearly found in the report.")

    # HbA1c
    if hba1c is not None:
        if hba1c >= 6.5:
            lines.append(
                f"HbA1c {hba1c:.1f}% is in the diabetes range, indicating high average blood sugar in the last 3 months."
            )
        elif hba1c >= 5.7:
            lines.append(
                f"HbA1c {hba1c:.1f}% is in the pre-diabetes range and shows increased risk for future diabetes."
            )
        else:
            lines.append(
                f"HbA1c {hba1c:.1f}% is in the normal range, indicating good long-term sugar control."
            )
    else:
        lines.append("HbA1c value could not be clearly found in the report.")

    # eAG
    if eag is not None:
        if eag > 152:
            lines.append(
                f"Estimated Average Glucose (eAG) {eag:.2f} mg/dL suggests long-term blood sugar is higher than ideal."
            )
        elif eag >= 117:
            lines.append(
                f"Estimated Average Glucose (eAG) {eag:.2f} mg/dL trends towards pre-diabetes."
            )
        else:
            lines.append(
                f"Estimated Average Glucose (eAG) {eag:.2f} mg/dL is roughly in a normal average range."
            )
    else:
        lines.append("Estimated average glucose (eAG) value could not be clearly found.")

    return lines


def build_diet_sections(values):
    """Return list of (title, [lines]) for UI cards/boxes (can be used by chatbot later)."""
    hb = values.get("hemoglobin")
    fs = values.get("fasting_sugar")
    chol = values.get("cholesterol")
    hba1c = values.get("hba1c")
    eag = values.get("eag")

    sections = []

    # Base healthy plan
    base = [
        "- Include 2–3 seasonal fruits daily (such as apple, orange, papaya).",
        "- Add salad to every major meal (cucumber, carrot, tomato etc.).",
        "- Use less refined oil and avoid very oily or deep-fried food.",
        "- Aim for at least 30 minutes of light to moderate physical activity daily.",
    ]

    # Low Hb / anaemia focus
    if hb is not None and hb < 12:
        iron_block = [
            "• Eat more green leafy vegetables like spinach, fenugreek, mustard leaves.",
            "• Include beetroot, pomegranate, black chickpeas, kidney beans, soybeans.",
            "• Use jaggery with roasted gram or sprouts as healthy snacks.",
            "• Combine iron-rich foods with vitamin C sources (lemon, orange) to improve absorption.",
        ]
        sections.append(("Iron-rich diet (for low haemoglobin)", iron_block))

    # Sugar / HbA1c / eAG issues
    sugar_issue = False
    if fs is not None and fs >= 100:
        sugar_issue = True
    if hba1c is not None and hba1c >= 5.7:
        sugar_issue = True
    if eag is not None and eag >= 117:
        sugar_issue = True

    if sugar_issue:
        sugar_block = [
            "• Avoid sweets, sugary drinks, desserts and heavy bakery products.",
            "• Prefer whole grains: chapati, porridge, oats, limited brown rice.",
            "• Maintain fixed meal timings and avoid very heavy late-night dinners.",
            "• Do brisk walking or light exercise for 30–40 minutes most days.",
            "• Follow prescribed medicines/insulin as advised by your doctor.",
        ]
        sections.append(("Blood sugar & HbA1c control", sugar_block))

    # Cholesterol focus
    if chol is not None and chol >= 200:
        chol_block = [
            "• Minimise deep-fried snacks such as samosa, pakora, chips.",
            "• Limit ghee and butter; use a small amount of cooking oil.",
            "• Add oats, flax seeds, almonds and walnuts for healthy fats.",
            "• Reduce red meat; prefer fish, pulses and lentils for protein.",
        ]
        sections.append(("Cholesterol management", chol_block))

    if not sections:
        sections.append(("General healthy routine", base))
    else:
        sections.insert(0, ("General healthy routine", base))

    return sections


def build_diet_chart(values):
    """Return diet plan as a single English text block (for Diet page / voice)."""
    sections = build_diet_sections(values)

    text = "Personalised Diet & Lifestyle Plan:\n"
    for title, lines in sections:
        text += f"\n{title}:\n"
        for l in lines:
            text += f"  {l}\n"
    return text


# ------------- TRANSLATION + VOICE -------------

def translate_text(text: str, target_code: str) -> str:
    # target_code is "en" / "hi" etc.
    if target_code not in ["en", "hi"]:
        target_code = "en"

    try:
        result = translator.translate(text, dest=target_code)
        return result.text
    except Exception as e:
        return text + f"\n\n(Translation error: {e})"


def generate_voice(text: str, lang_code: str, report_id: int):
    from gtts import gTTS  # lazy import

    if lang_code not in ["en", "hi"]:
        lang_code = "en"

    filename = f"report_{report_id}_{lang_code}.mp3"
    path = os.path.join(AUDIO_DIR, filename)

    tts = gTTS(text=text, lang=lang_code)
    tts.save(path)
    return path


# ------------- SMALL UTILS -------------

def to_float_or_none(s: str):
    s = (s or "").strip()
    if not s:
        return None
    s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def make_new_history_record(history, patient, values, lang_code, text):
    last_id = history[-1]["id"] if history else 0
    record_id = last_id + 1
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    record = {
        "id": record_id,
        "time": timestamp,
        "patient": patient,
        "values": values,
        "language": lang_code,
        "text": text,
    }
    history.append(record)
    save_history(history)
    return record_id, history
