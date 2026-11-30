"""
OPD-Scribe FastAPI Application
Serves the voice-first outpatient clinical assistant frontend and NLP structuring endpoints.
Works with zero external API keys out of the box.
"""

import os
from typing import Dict, Any
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.parser import parse_dictation, apply_voice_command

app = FastAPI(
    title="OPD-Scribe — Voice-First Clinical Assistant for Bharat",
    version="1.0.0",
)


class DictationRequest(BaseModel):
    transcript: str = Field(..., min_length=2)
    language: str = Field(default="hi")


class VoiceEditRequest(BaseModel):
    current_rx: Dict[str, Any]
    command: str = Field(..., min_length=2)
    language: str = Field(default="hi")


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "OPD-Scribe",
        "keyless_mode": True,
        "optional_llm_configured": bool(os.getenv("OPTIONAL_OPENAI_API_KEY")),
    }


@app.get("/api/samples")
def get_demo_samples():
    return {
        "samples": [
            {
                "id": "viral_fever",
                "title": "Case 1: Viral Fever & Sore Throat (Hinglish)",
                "transcript": (
                    "Patient Sunita, 52 female, 4 din se sukhi khansi aur halki bukhar hai, "
                    "BP 135/85, Azithromycin 500 din mein ek baar khane ke baad 3 din ke liye, "
                    "aur Paracetamol 650 bukhar hone par, aur CBC test karwana hai."
                ),
            },
            {
                "id": "gastritis",
                "title": "Case 2: Acidity & Weakness (Hinglish)",
                "transcript": (
                    "Patient Ramesh, 44 male, 3 din se pet dard aur gas hai, "
                    "Pan 40 khali pet subah 5 din ke liye, aur ORS powder lena hai."
                ),
            },
            {
                "id": "safety_check",
                "title": "Case 3: Ambiguous Dosage Safety Check",
                "transcript": (
                    "Patient Meena, 60 female, bukhar aur jukam 2 din se, "
                    "Dolo 900 subah shaam aur Cetirizine raat ko."
                ),
            },
        ]
    }


@app.post("/api/parse")
def parse_clinical_speech(payload: DictationRequest):
    return parse_dictation(payload.transcript, lang=payload.language)


@app.post("/api/edit")
def edit_clinical_speech(payload: VoiceEditRequest):
    return apply_voice_command(payload.current_rx, payload.command, lang=payload.language)


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_index():
    return FileResponse("static/index.html")