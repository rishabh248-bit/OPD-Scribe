from fpdf import FPDF

class PitchDeck(FPDF):
    def header(self):
        # Dark navy top accent bar
        self.set_fill_color(11, 31, 58)
        self.rect(0, 0, 297, 14, style="F")
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(203, 213, 225)
        self.set_xy(14, 4)
        self.cell(0, 6, "OPD-SCRIBE  |  HEALTHCARE ACCESS  |  SCALER x WISPR FLOW BUILD FOR BHARAT", align="L")

    def footer(self):
        self.set_y(-11)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, f"Rishabh Bhardwaj  |  Slide {self.page_no()} of 5", align="R")

    def add_slide_title(self, tag, title):
        self.set_xy(16, 20)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(15, 98, 254)
        self.cell(0, 6, tag.upper(), ln=True)
        self.set_x(16)
        self.set_font("Helvetica", "B", 22)
        self.set_text_color(22, 22, 22)
        self.cell(0, 11, title, ln=True)
        self.set_draw_color(224, 224, 224)
        self.line(16, 39, 281, 39)

    def add_section_card(self, x, y, w, h, heading, bullets, accent=(15, 98, 254)):
        self.set_fill_color(248, 250, 252)
        self.set_draw_color(226, 232, 240)
        self.rect(x, y, w, h, style="DF")
        # Left accent strip
        self.set_fill_color(*accent)
        self.rect(x, y, 3, h, style="F")

        self.set_xy(x + 7, y + 5)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(11, 31, 58)
        self.cell(w - 12, 7, heading, ln=True)

        curr_y = y + 14
        self.set_font("Helvetica", "", 11)
        self.set_text_color(51, 65, 85)
        for b in bullets:
            self.set_xy(x + 7, curr_y)
            self.multi_cell(w - 12, 6, f"- {b}")
            curr_y = self.get_y() + 2


pdf = PitchDeck(orientation="L", unit="mm", format="A4")
pdf.set_auto_page_break(auto=False)

# SLIDE 1: Title Slide
pdf.add_page()
pdf.set_fill_color(244, 247, 251)
pdf.rect(0, 14, 297, 196, style="F")
pdf.set_xy(20, 48)
pdf.set_font("Helvetica", "B", 12)
pdf.set_text_color(15, 98, 254)
pdf.cell(0, 8, "HEALTHCARE ACCESS  |  VOICE-FIRST PROTOTYPE FOR INDIA", ln=True)

pdf.set_x(20)
pdf.set_font("Helvetica", "B", 34)
pdf.set_text_color(11, 31, 58)
pdf.cell(0, 16, "OPD-Scribe", ln=True)

pdf.set_x(20)
pdf.set_font("Helvetica", "", 18)
pdf.set_text_color(51, 65, 85)
pdf.multi_cell(245, 10, "Turning 15-second code-mixed Hinglish doctor dictations into standardized digital prescriptions and plain-language vernacular dosage cards.")

pdf.add_section_card(
    20, 115, 257, 52,
    "Why Voice-First Matters in Indian OPDs",
    [
        "Zero-friction clinical capture: Doctors speak naturally during patient exams without touching a keyboard.",
        "Dual output in <15 seconds: Standardized Digital Rx for doctors + visual regional dosage guide (Hindi, Marathi, Tamil) for patients.",
        "Built-in medication safety: Flags unusual or missing drug dosages in amber for immediate voice confirmation."
    ],
    accent=(25, 128, 56)
)

# SLIDE 2: Problem & Solution
pdf.add_page()
pdf.add_slide_title("01 / Problem & Solution", "Solving the 2-Minute Indian OPD Documentation Bottleneck")
pdf.add_section_card(
    16, 46, 128, 138,
    "The Problem",
    [
        "Indian OPD doctors see 60-100+ patients daily with only 2-3 minutes per consultation.",
        "Typing into traditional EMR software cuts patient capacity in half and breaks eye contact.",
        "Doctors rely on rushed, abbreviated English paper slips that non-English-speaking patients cannot read.",
        "Result: Widespread medication timing errors at home and zero structured digital health records."
    ],
    accent=(218, 30, 40)
)
pdf.add_section_card(
    153, 46, 128, 138,
    "Our Voice-First Solution",
    [
        "Hands-Free Hinglish Dictation: Doctors speak symptoms, vitals, medicines, and lab orders naturally.",
        "Instant Clinical Structuring: Extracts patient info, vitals, drugs, meal timing, and lab tests automatically.",
        "Vernacular Care Card: Translates dosages into Hindi, Marathi, or Tamil with morning/afternoon/night icons.",
        "Voice Editing & Safety Checks: Supports hands-free edits ('Change Azithromycin to 5 days') and flags risky doses."
    ],
    accent=(25, 128, 56)
)

# SLIDE 3: Who It Is For
pdf.add_page()
pdf.add_slide_title("02 / Who It Is For", "Built for High-Volume Clinics & Vernacular Patients Across Bharat")
pdf.add_section_card(
    16, 46, 128, 138,
    "Primary Users (Healthcare Providers)",
    [
        "1.3+ million registered doctors across India.",
        "30,000+ Primary Health Centres (PHCs) and standalone Tier-2 / Tier-3 outpatient clinics.",
        "Doctors managing tens of millions of daily outpatient consultations under severe time pressure.",
        "Directly supports Ayushman Bharat Digital Mission (ABDM) goals for structured digital prescriptions."
    ],
    accent=(15, 98, 254)
)
pdf.add_section_card(
    153, 46, 128, 138,
    "Secondary Beneficiaries (Patients & Caregivers)",
    [
        "500+ million non-English-speaking citizens across Tier-2, Tier-3, and rural India.",
        "Elderly patients and family caregivers managing chronic conditions (diabetes, hypertension) and acute infections.",
        "Eliminates confusion over English medical abbreviations (OD, BD, TDS, SOS) and meal timing.",
        "Shareable via WhatsApp or print right at the clinic counter."
    ],
    accent=(25, 128, 56)
)

# SLIDE 4: What It Depends On
pdf.add_page()
pdf.add_slide_title("03 / Architecture & Dependencies", "Lightweight, Keyless-First Stack with Offline Resilience")
pdf.add_section_card(
    16, 46, 128, 138,
    "Core Services & Tech Dependencies",
    [
        "Speech Capture & TTS: Browser Web Speech API (SpeechRecognition & speechSynthesis) for real-time Indian-English/Hinglish dictation and audio confirmation; upgradeable to Wispr Flow / Bhashini ASR.",
        "Clinical NLP Engine: Deterministic Python FastAPI parser backed by a curated Indian Pharmacopoeia dictionary, dosage safety bounds, and vernacular templates.",
        "Deployment: Single-command Docker container (port 3000) requiring zero secret API keys."
    ],
    accent=(15, 98, 254)
)
pdf.add_section_card(
    153, 46, 128, 138,
    "What Happens If APIs Get Costly or Fail?",
    [
        "Zero Per-Visit API Cost: Client-side browser speech + local Python dictionary extraction runs at Rs. 0 marginal cost per consultation.",
        "Graceful Offline/Low-Bandwidth Continuity: Even if optional cloud LLMs or external ASR endpoints spike in cost or go offline in Tier-3 clinics, core prescription structuring and safety alerts keep working without interruption.",
        "Deterministic Safety: Medical dosage bounds never hallucinate."
    ],
    accent=(245, 158, 11)
)

# SLIDE 5: Launch Plan
pdf.add_page()
pdf.add_slide_title("04 / Launch & Growth Plan", "Phased Rollout from Local Clinic Pilots to Bharat-Wide Scale")
pdf.add_section_card(
    16, 46, 265, 42,
    "Phase 1 (Months 1-2): High-Volume Clinic Pilot in NCR & Tier-2 UP",
    [
        "Onboard 25-50 general physicians and polyclinics in Greater Noida and nearby Tier-2 towns for free daily OPD pilots; measure documentation time reduction (<20 sec vs 90 sec) and expand regional drug-brand vocabulary."
    ],
    accent=(15, 98, 254)
)
pdf.add_section_card(
    16, 94, 265, 42,
    "Phase 2 (Months 3-4): WhatsApp Care-Card & Local Pharmacy Viral Loop",
    [
        "Every vernacular patient dosage card shared on WhatsApp includes a subtle clinic badge, driving organic inbound adoption from neighboring clinics and local pharmacies tired of deciphering handwritten slips."
    ],
    accent=(25, 128, 56)
)
pdf.add_section_card(
    16, 142, 265, 42,
    "Phase 3 (Months 5-6): Freemium Clinic SaaS & ABDM Integration",
    [
        "Keep core voice prescription generation free forever for solo doctors; monetize at Rs. 499/month for multi-doctor clinic analytics, automated patient follow-up reminders, and ABHA/FHIR digital health record sync."
    ],
    accent=(11, 31, 58)
)

pdf.output("OPD-Scribe-Pitch-Deck.pdf")
print("Generated OPD-Scribe-Pitch-Deck.pdf successfully!") 