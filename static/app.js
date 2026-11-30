let currentRx = null;
let recognition = null;
let isRecording = false;
let voiceMode = "new"; // "new" or "edit"

const transcriptBox = document.getElementById("transcriptBox");
const micBtn = document.getElementById("micBtn");
const editMicBtn = document.getElementById("editMicBtn");
const waveform = document.getElementById("waveform");
const patientLang = document.getElementById("patientLang");
const safetyBanner = document.getElementById("safetyBanner");

// Initialize Web Speech API if supported by browser
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let manualStop = false;
let finalTranscriptBuffer = "";

if (SpeechRecognition) {
  recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.continuous = true;
  recognition.interimResults = true;

  recognition.onstart = () => {
    isRecording = true;
    manualStop = false;
    waveform.classList.add("active");
    micBtn.classList.add("recording");
    micBtn.textContent = "⏹ Stop Listening";
  };

  recognition.onresult = (event) => {
    let interim = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const piece = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalTranscriptBuffer += piece + " ";
      } else {
        interim += piece;
      }
    }
    const combined = (finalTranscriptBuffer + interim).trim();
    if (voiceMode === "new") {
      // Only show live text while speaking; wait until Stop Listening to parse & speak back
      transcriptBox.value = combined;
    } else if (finalTranscriptBuffer.trim()) {
      const cmd = finalTranscriptBuffer.trim();
      finalTranscriptBuffer = "";
      manualStop = true;
      recognition.stop();
      applyVoiceEdit(cmd);
    }
  };

  recognition.onerror = (event) => {
    console.warn("Speech error:", event.error);
    if (event.error === "network") {
      alert("Browser blocked cloud speech service (common in Brave). Open http://127.0.0.1:3000 in Microsoft Edge or Chrome for live mic!");
      manualStop = true;
    } else if (event.error === "not-allowed") {
      alert("Microphone permission denied. Please allow mic access in the browser address bar.");
      manualStop = true;
    }
  };

  recognition.onend = () => {
    // Auto-restart if user hasn't clicked Stop yet
    if (!manualStop && isRecording) {
      try {
        recognition.start();
        return;
      } catch (e) {}
    }
    stopRecordingUI();
  };
}

function stopRecordingUI() {
  isRecording = false;
  waveform.classList.remove("active");
  micBtn.classList.remove("recording");
  micBtn.innerHTML = '<span class="pulse-dot"></span> Start Live Mic';
}

micBtn.addEventListener("click", () => {
  if (!recognition) {
    alert("Live microphone requires Chrome or Edge. Use the sample cases below to test immediately!");
    return;
  }
  if (isRecording) {
    manualStop = true;
    recognition.stop();
    if (voiceMode === "new" && transcriptBox.value.trim()) {
      parseTranscript(transcriptBox.value.trim());
    }
  } else {
    window.speechSynthesis.cancel();
    voiceMode = "new";
    finalTranscriptBuffer = "";
    transcriptBox.value = "";
    recognition.start();
  }
});

editMicBtn.addEventListener("click", () => {
  if (!recognition) {
    const cmd = prompt("Enter voice edit command (e.g., 'Change Azithromycin to 5 days' or 'Confirm dosage'):");
    if (cmd) applyVoiceEdit(cmd);
    return;
  }
  voiceMode = "edit";
  recognition.start();
});

document.getElementById("parseBtn").addEventListener("click", () => {
  parseTranscript(transcriptBox.value);
});

patientLang.addEventListener("change", () => {
  if (transcriptBox.value.trim()) {
    parseTranscript(transcriptBox.value);
  }
});

document.getElementById("speakConfirmBtn").addEventListener("click", () => {
  if (!currentRx) return;
  const medCount = currentRx.medications.length;
  const labCount = currentRx.labs.length;
  const msg = currentRx.safety_alert
    ? currentRx.voice_prompt
    : `Prescription generated for ${currentRx.patient.name}. ${medCount} medicines and ${labCount} lab tests added.`;
  speakText(msg);
});

document.getElementById("whatsappBtn").addEventListener("click", () => {
  if (!currentRx) return;
  const lines = currentRx.medications.map(
    (m) => `• ${m.vernacular_name} — ${m.frequency_local} (${m.meal_local}) [${m.days} दिन]`
  );
  alert(
    `WhatsApp Message Ready for ${currentRx.patient.name}:\n\n` +
      lines.join("\n") +
      "\n\nSent via OPD-Scribe Bharat."
  );
});

function speakText(text) {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "en-IN";
  utter.rate = 1.02;
  window.speechSynthesis.speak(utter);
}

async function parseTranscript(text) {
  if (!text.trim()) return;
  const res = await fetch("/api/parse", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ transcript: text, language: patientLang.value }),
  });
  currentRx = await res.json();
  editMicBtn.disabled = false;
  renderDashboard(currentRx);
  if (currentRx.safety_alert) {
    speakText(currentRx.voice_prompt);
  }
}

async function applyVoiceEdit(command) {
  if (!currentRx) return;
  const res = await fetch("/api/edit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      current_rx: currentRx,
      command,
      language: patientLang.value,
    }),
  });
  currentRx = await res.json();
  renderDashboard(currentRx);
  if (currentRx.last_action) {
    speakText(currentRx.last_action);
  }
}

function renderDashboard(rx) {
  // Patient info
  document.getElementById("rxName").textContent = rx.patient.name;
  document.getElementById("rxAgeSex").textContent = `${rx.patient.age} / ${rx.patient.gender}`;

  // Vitals
  const vitalsEl = document.getElementById("rxVitals");
  vitalsEl.innerHTML = "";
  const vitalEntries = Object.entries(rx.vitals || {});
  if (vitalEntries.length === 0) {
    vitalsEl.innerHTML = '<span class="vital-chip">Vitals: Within Normal Limits</span>';
  } else {
    vitalEntries.forEach(([k, v]) => {
      vitalsEl.innerHTML += `<span class="vital-chip">${k}: ${v}</span>`;
    });
  }

  // Symptoms
  const symEl = document.getElementById("rxSymptoms");
  symEl.innerHTML = rx.symptoms.map((s) => `<li>${s}</li>`).join("");

  // Medications table
  const medBody = document.getElementById("rxMedBody");
  medBody.innerHTML = rx.medications
    .map(
      (m) => `
      <tr class="${m.needs_confirmation ? "row-warn" : ""}">
        <td><strong>${m.name}</strong><br><small>${m.category}</small></td>
        <td>${m.dose} ${m.needs_confirmation ? "⚠️" : "✅"}</td>
        <td>${m.frequency_en}<br><small>${m.meal_en}</small></td>
        <td>${m.days} days</td>
      </tr>`
    )
    .join("");

  // Labs
  const labEl = document.getElementById("rxLabs");
  labEl.innerHTML =
    rx.labs.length > 0
      ? rx.labs.map((l) => `<li>${l}</li>`).join("")
      : "<li>No lab tests ordered</li>";

  // Safety Banner
  if (rx.safety_alert) {
    safetyBanner.classList.remove("hidden");
    safetyBanner.innerHTML = `
      <span>⚠️ <strong>Safety Verification Needed:</strong> ${rx.voice_prompt}</span>
      <button class="btn btn-sm btn-dark" onclick="applyVoiceEdit('Confirm dosage')">✔ Confirm by Voice/Tap</button>
    `;
  } else {
    safetyBanner.classList.add("hidden");
  }

  // Vernacular Patient Card
  const langTitles = {
    hi: "मरीज के लिए दवा की जानकारी (हिन्दी)",
    mr: "रुग्णासाठी औषधांची माहिती (मराठी)",
    ta: "நோயாளிக்கான மருந்து விவரம் (தமிழ்)",
  };
  document.getElementById("patientCardTitle").textContent = langTitles[rx.language] || langTitles.hi;
  document.getElementById("patientGreeting").innerHTML =
    `नमस्ते <strong>${rx.patient.name}</strong> जी, आपकी दवाइयों का सही समय नीचे दिया गया है:`;

  const slotLabels = {
    morning: "🌅 सुबह (Morning)",
    afternoon: "☀️ दोपहर (Afternoon)",
    night: "🌙 रात (Night)",
    sos: "🌡️ जरूरत पड़ने पर (SOS)",
  };

  const vList = document.getElementById("vernacularMedsList");
  vList.innerHTML = rx.medications
    .map(
      (m) => `
      <div class="v-med-item">
        <h4>💊 ${m.vernacular_name} (${m.dose})</h4>
        <div class="v-med-meta">${m.frequency_local} • <strong>${m.meal_local}</strong> • ${m.days} दिन तक</div>
        <div class="slot-badges">
          ${m.slots.map((s) => `<span class="slot-badge">${slotLabels[s] || s}</span>`).join("")}
        </div>
      </div>`
    )
    .join("");

  const labNote = document.getElementById("vernacularLabNote");
  labNote.innerHTML =
    rx.labs.length > 0
      ? `🧪 <strong>सुझाई गई जांच (Lab Tests):</strong> ${rx.labs.join(", ")}`
      : "✅ कोई अतिरिक्त जांच नहीं लिखी गई है।";
}

async function init() {
  const res = await fetch("/api/samples");
  const data = await res.json();
  const container = document.getElementById("sampleContainer");

  data.samples.forEach((sample) => {
    const btn = document.createElement("button");
    btn.className = "sample-btn";
    btn.textContent = sample.title;
    btn.onclick = () => {
      transcriptBox.value = sample.transcript;
      parseTranscript(sample.transcript);
    };
    container.appendChild(btn);
  });
}

init();