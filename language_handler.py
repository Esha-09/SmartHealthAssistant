# language_handler.py
# ---------------------------------------------
# CENTRAL LANGUAGE MESSAGE SYSTEM
# ---------------------------------------------

LANG_PACK = {
    "English": {
        "analyze_first": "Please analyze the report first.",
        "diet_first": "Please analyze the report first to generate the diet plan.",
        "no_report_text": "No report text found.",
        "file_error": "Unable to read the file.",
        "voice_error": "Unable to generate voice.",
        "voice_play_error": "Unable to play voice output.",
        "login_missing": "Please enter your name.",
        "diet_not_generated": "Diet plan has not been generated yet.",
        "history_empty": "No previous reports or diet entries found.",
        "upload_error": "Could not load the selected report file.",
    },

    "Hindi": {
        "analyze_first": "कृपया पहले रिपोर्ट का विश्लेषण करें।",
        "diet_first": "डाइट प्लान बनाने के लिए पहले रिपोर्ट का विश्लेषण करें।",
        "no_report_text": "रिपोर्ट में कोई टेक्स्ट नहीं मिला।",
        "file_error": "फ़ाइल को पढ़ने में समस्या हुई।",
        "voice_error": "वॉइस तैयार करने में समस्या हुई।",
        "voice_play_error": "वॉइस प्ले करने में समस्या हुई।",
        "login_missing": "कृपया अपना नाम दर्ज करें।",
        "diet_not_generated": "डाइट प्लान अभी तक तैयार नहीं हुआ है।",
        "history_empty": "अभी तक कोई रिपोर्ट या डाइट एंट्री सेव नहीं है।",
        "upload_error": "चुनी हुई रिपोर्ट लोड नहीं हो पाई।",
    },

    "Hinglish": {
        "analyze_first": "Pehle report ko analyze karo.",
        "diet_first": "Diet plan ke liye pehle report analyze karo.",
        "no_report_text": "Report me koi text nahi mila.",
        "file_error": "File read nahi ho payi.",
        "voice_error": "Voice generate nahi ho payi.",
        "voice_play_error": "Voice play nahi ho payi.",
        "login_missing": "Please apna naam daalo.",
        "diet_not_generated": "Diet plan abhi generate nahi hua.",
        "history_empty": "Abhi tak koi report ya diet entry save nahi hui.",
        "upload_error": "Report load nahi ho payi.",
    }
}


def get_msg(language, key):
    """
    Returns proper message from language pack.
    If a message/language is missing → fallback to English.
    """
    if language not in LANG_PACK:
        language = "English"

    return LANG_PACK.get(language, {}).get(key, LANG_PACK["English"].get(key, ""))
