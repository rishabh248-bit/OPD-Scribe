"""
Code-Mixed Hinglish Clinical Dictation Parser & Voice Command Engine.
Extracts patient demographics, vitals, symptoms, medicines, dosages, safety alerts,
and supports follow-up voice edits (e.g., 'change azithromycin to 5 days').
"""

import re
from typing import Dict, List, Any
from app.medicines import (
    INDIAN_MEDICINES,
    SYMPTOM_LEXICON,
    LAB_TESTS,
    FREQUENCY_TRANSLATIONS,
    MEAL_TRANSLATIONS,
)


def extract_patient_info(text: str) -> Dict[str, Any]:
    lower = text.lower()
    name = "Walk-in Patient"
    age = "--"
    gender = "--"

    name_match = re.search(
        r"(?:patient|naam|name)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)?)", text, re.IGNORECASE
    )
    if name_match:
        candidate = name_match.group(1).strip()
        stop_words = {"male", "female", "age", "umra", "saal", "ji", "hai"}
        tokens = [w for w in candidate.split() if w.lower() not in stop_words]
        if tokens:
            name = " ".join(tokens[:2]).title()

    age_match = re.search(r"\b(\d{1,3})\s*(?:year|years|yr|yrs|saal|male|female|m\b|f\b)", lower)
    if age_match:
        age = f"{age_match.group(1)} yrs"

    if re.search(r"\b(?:female|mahila|woman|girl|f)\b", lower):
        gender = "Female"
    elif re.search(r"\b(?:male|purush|man|boy|m)\b", lower):
        gender = "Male"

    return {"name": name, "age": age, "gender": gender}


def extract_vitals(text: str) -> Dict[str, str]:
    lower = text.lower()
    vitals = {}

    bp_match = re.search(r"(?:bp|blood pressure)\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})", lower)
    if bp_match:
        vitals["BP"] = bp_match.group(1).replace(" ", "") + " mmHg"

    temp_match = re.search(r"(?:temp|temperature|bukhar)\s*[:\-]?\s*(\d{2,3}(?:\.\d)?)\s*(?:f|c)?", lower)
    if temp_match:
        vitals["Temp"] = f"{temp_match.group(1)} °F"

    spo2_match = re.search(r"(?:spo2|oxygen)\s*[:\-]?\s*(\d{2,3})\s*%?", lower)
    if spo2_match:
        vitals["SpO2"] = f"{spo2_match.group(1)}%"

    pulse_match = re.search(r"(?:pulse|hr)\s*[:\-]?\s*(\d{2,3})", lower)
    if pulse_match:
        vitals["Pulse"] = f"{pulse_match.group(1)} bpm"

    return vitals


def extract_symptoms(text: str) -> List[str]:
    lower = text.lower()
    found = []
    duration_match = re.search(r"(\d+)\s*(?:din|days|day|hafte|weeks)", lower)
    duration_suffix = f" ({duration_match.group(1)} days)" if duration_match else ""

    for key, label in SYMPTOM_LEXICON.items():
        if re.search(r"\b" + re.escape(key) + r"\b", lower):
            if label not in found:
                found.append(label)

    if found and duration_suffix:
        found[0] = found[0] + duration_suffix

    return found or ["General Outpatient Consultation"]


def extract_labs(text: str) -> List[str]:
    lower = text.lower()
    labs = []
    for key, label in LAB_TESTS.items():
        if re.search(r"\b" + re.escape(key) + r"\b", lower):
            if label not in labs:
                labs.append(label)
    return labs


def _detect_frequency(segment: str) -> str:
    if any(k in segment for k in ["teen baar", "thrice", "tds", "3 times", "1-1-1"]):
        return "TDS"
    if any(k in segment for k in ["do baar", "subah shaam", "subah-shaam", "twice", "bd", "2 times", "1-0-1"]):
        return "BD"
    if any(k in segment for k in ["bukhar hone par", "dard hone par", "jarurat", "sos", "as needed"]):
        return "SOS"
    return "OD"


def _detect_meal(segment: str) -> str:
    if any(k in segment for k in ["khali pet", "khane se pehle", "before food", "before meal", "empty stomach"]):
        return "before_food"
    return "after_food"


def _detect_days(segment: str) -> int:
    # Find all "<number> din/days" occurrences and pick a realistic duration (1-60 days),
    # avoiding drug strength numbers like "500 din mein ek baar"
    matches = re.findall(r"\b(\d{1,3})\s*(?:din|days|day)\b", segment)
    for m in matches:
        val = int(m)
        if 1 <= val <= 60:
            return val
    return 3


def extract_medications(text: str, lang: str = "hi") -> List[Dict[str, Any]]:
    lower = text.lower()
    meds = []

    for med_key, meta in INDIAN_MEDICINES.items():
        matched_alias = None
        match_pos = -1
        for alias in meta["aliases"]:
            m = re.search(r"\b" + re.escape(alias) + r"\b", lower)
            if m:
                matched_alias = alias
                match_pos = m.start()
                break

        if not matched_alias:
            continue

        # Look at window around medicine mention for dose, frequency, meal timing, and days
        window = lower[max(0, match_pos - 10) : min(len(lower), match_pos + 95)]
        dose_match = re.search(
            r"\b" + re.escape(matched_alias) + r"\s*(\d{2,4}(?:\.\d)?)\s*(?:mg|ml)?",
            window,
        )

        needs_confirmation = False
        warning_reason = ""

        if dose_match:
            raw_dose = dose_match.group(1)
            dose_str = f"{raw_dose} mg"
            if raw_dose not in meta["safe_doses"]:
                needs_confirmation = True
                warning_reason = f"Unusual dosage ({dose_str}) detected — verify via voice"
        else:
            dose_str = meta["default_dose"]
            if med_key != "ors":
                needs_confirmation = True
                warning_reason = f"Dosage not spoken — defaulted to {dose_str}"

        freq_code = _detect_frequency(window)
        meal_code = _detect_meal(window)
        days = _detect_days(window)

        freq_meta = FREQUENCY_TRANSLATIONS[freq_code]
        meal_meta = MEAL_TRANSLATIONS[meal_code]

        meds.append(
            {
                "key": med_key,
                "name": meta["canonical"],
                "dose": dose_str,
                "category": meta["category"],
                "frequency_code": freq_code,
                "frequency_en": freq_meta["en"],
                "frequency_local": freq_meta.get(lang, freq_meta["hi"]),
                "slots": freq_meta["slots"],
                "meal_en": meal_meta["en"],
                "meal_local": meal_meta.get(lang, meal_meta["hi"]),
                "days": days,
                "vernacular_name": meta.get(lang, meta["hi"]),
                "needs_confirmation": needs_confirmation,
                "warning_reason": warning_reason,
            }
        )

    return meds


def parse_dictation(transcript: str, lang: str = "hi") -> Dict[str, Any]:
    patient = extract_patient_info(transcript)
    vitals = extract_vitals(transcript)
    symptoms = extract_symptoms(transcript)
    medications = extract_medications(transcript, lang=lang)
    labs = extract_labs(transcript)

    flagged = [m["name"] for m in medications if m["needs_confirmation"]]
    voice_prompt = ""
    if flagged:
        voice_prompt = f"Please confirm dosage for {', '.join(flagged)}."

    return {
        "transcript": transcript,
        "language": lang,
        "patient": patient,
        "vitals": vitals,
        "symptoms": symptoms,
        "medications": medications,
        "labs": labs,
        "safety_alert": bool(flagged),
        "voice_prompt": voice_prompt,
    }


def apply_voice_command(current_rx: Dict[str, Any], command: str, lang: str = "hi") -> Dict[str, Any]:
    """
    Applies incremental voice edits like:
    - 'Change Azithromycin to 5 days'
    - 'Confirm dosage'
    - 'Add CBC test'
    """
    lower = command.lower()
    updated = dict(current_rx)
    meds = [dict(m) for m in updated.get("medications", [])]
    labs = list(updated.get("labs", []))
    action_feedback = "Updated prescription."

    # 1. Confirm flagged dosages
    if any(k in lower for k in ["confirm", "verify", "theek hai", "sahi hai", "ok"]):
        for m in meds:
            m["needs_confirmation"] = False
            m["warning_reason"] = ""
        action_feedback = "All dosages verified and locked."

    # 2. Change duration of a specific medicine
    days_match = re.search(r"(\d+)\s*(?:din|days|day)", lower)
    if days_match:
        new_days = int(days_match.group(1))
        for m in meds:
            meta = INDIAN_MEDICINES.get(m["key"], {})
            if any(alias in lower for alias in meta.get("aliases", [m["key"]])):
                m["days"] = new_days
                action_feedback = f"Updated {m['name']} duration to {new_days} days."

    # 3. Add lab tests
    new_labs = extract_labs(command)
    if new_labs:
        for lab in new_labs:
            if lab not in labs:
                labs.append(lab)
        action_feedback = f"Added lab order: {', '.join(new_labs)}."

    # 4. Add any newly dictated medicines
    new_meds = extract_medications(command, lang=lang)
    existing_keys = {m["key"] for m in meds}
    for nm in new_meds:
        if nm["key"] not in existing_keys:
            meds.append(nm)
            action_feedback = f"Added {nm['name']} ({nm['dose']})."

    flagged = [m["name"] for m in meds if m.get("needs_confirmation")]
    updated["medications"] = meds
    updated["labs"] = labs
    updated["safety_alert"] = bool(flagged)
    updated["voice_prompt"] = f"Please confirm dosage for {', '.join(flagged)}." if flagged else ""
    updated["last_action"] = action_feedback
    return updated