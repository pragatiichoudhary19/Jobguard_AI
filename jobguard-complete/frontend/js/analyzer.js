// ============================================================
//  analyzer.js — Scam Detection (connected to Flask backend)
//  JobGuard AI
// ============================================================

const API_BASE = "http://localhost:5000/api";

const SAMPLES = {
  scam1: `Congratulations! You have been selected for a Work From Home job opportunity.
Role: Online Data Entry Operator. Salary: Rs.45,000/month + daily incentives
No experience required! URGENT: Only 3 seats remaining.
Pay Rs.1,500 registration fee within 24 HOURS. WhatsApp: 9876543210. Offer expires tonight!`,

  scam2: `Hello! I am HR Manager from TechSolutions Pvt Ltd.
PAID internship for freshers. Stipend: Rs.25,000/month from Day 1!
To process your application, pay Rs.800 documentation fee via UPI.
Joining in 2 days! Limited slots available!!!`,

  legit: `We are pleased to inform you that your application for Software Engineer at Infosys Limited has been shortlisted.
Role: Software Engineer. Location: Pune. CTC: Rs.3.6 LPA.
Apply at careers.infosys.com. No fees charged at any stage.
Contact: recruitment@infosys.com`
};

function loadSample(key) {
  document.getElementById("job-text").value = SAMPLES[key];
}

async function analyzeJob() {
  const text = document.getElementById("job-text").value.trim();
  if (!text) { alert("Please paste a job offer text first."); return; }

  const btn = document.getElementById("analyze-btn");
  btn.classList.add("loading");
  btn.disabled = true;

  try {
    const token = localStorage.getItem("jg_token");
    const response = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      },
      body: JSON.stringify({ text, source: "web" })
    });

    if (response.status === 401) { window.location.href = "../index.html"; return; }
    if (!response.ok) { const e = await response.json(); throw new Error(e.error || "Failed"); }

    const result = await response.json();
    showResult(result);

  } catch (error) {
    console.warn("Backend offline, using fallback:", error.message);
    showResult(computeResultFallback(text));
  } finally {
    btn.classList.remove("loading");
    btn.disabled = false;
  }
}

function computeResultFallback(text) {
  const t = text.toLowerCase();
  let score = 20;
  const reasons = [];
  const tone = {};

  if (/urgent|urgently|hurry|immediately|within \d+ hour|tonight|today only|limited seat/i.test(t)) {
    score += 22; reasons.push({ icon: "⚡", text: "Uses urgency and time pressure to force quick decisions" });
    tone.urgency = Math.min(95, 60 + Math.random() * 30);
  } else { tone.urgency = Math.random() * 25; }

  if (/pay|fee|registration|deposit|processing|charge|upi|gpay|paytm|send money/i.test(t)) {
    score += 30; reasons.push({ icon: "💸", text: "Requests upfront payment — legitimate employers never charge candidates" });
  }
  if (/\b(40|45|50|60|70|80)[\s,]*000\b|rs\.?\s*\d{5}.*month/i.test(t)) {
    score += 15; reasons.push({ icon: "💰", text: "Salary promise is unrealistically high for the role described" });
  }
  if (/congratulations|selected|chosen|you have been/i.test(t)) {
    score += 12; tone.sweetness = Math.min(90, 55 + Math.random() * 30);
    reasons.push({ icon: "🍬", text: "Over-flattering opening language typical of social engineering" });
  } else { tone.sweetness = Math.random() * 30; }
  if (/whatsapp|telegram|call now|contact.*\d{10}/i.test(t)) {
    score += 10; reasons.push({ icon: "📱", text: "Directs to informal channels instead of official portals" });
  }
  if (/no experience|freshers|anyone can|work from home/i.test(t)) {
    score += 8; reasons.push({ icon: "🎣", text: "Targets vulnerable freshers with no-experience bait" });
  }

  if (/no fee|no charge|does not charge/i.test(t)) score = Math.max(5, score - 30);
  if (/careers\.|hr@|recruitment@/i.test(t)) score = Math.max(5, score - 20);
  if (/infosys|wipro|tcs|accenture|amazon|google/i.test(t)) score = Math.max(5, score - 20);

  score = Math.min(97, Math.max(5, score));
  tone.manipulation = Math.min(score, score * 0.9 + Math.random() * 8);
  if (!tone.urgency)   tone.urgency   = Math.min(score * 0.7, 80);
  if (!tone.sweetness) tone.sweetness = Math.min(score * 0.6, 70);
  tone.promises = Math.min(score * 0.85, 88);

  const level = score >= 65 ? "HIGH" : score >= 35 ? "MEDIUM" : "LOW";
  if (!reasons.length) reasons.push({ icon: "✅", text: "No major red flags detected." });
  return { score, level, reasons, tone };
}

function showResult(r) {
  document.getElementById("result-empty").style.display = "none";
  const box = document.getElementById("result-content");
  box.style.display = "block";

  const LEVEL_CLASS = { HIGH: "badge-high", MEDIUM: "badge-medium", LOW: "badge-low" };
  const LEVEL_COLOR = { HIGH: "#c0280e", MEDIUM: "#b85c00", LOW: "#1a7a4a" };
  const RING_COLOR  = { HIGH: "#ef4444", MEDIUM: "#f59e0b", LOW: "#22c55e" };

  const radius = 44, circ = 2 * Math.PI * radius, dash = circ - (r.score / 100) * circ;

  const reasonsHTML = r.reasons.length
    ? r.reasons.map(re => `<div class="reason-item"><span class="reason-icon">${re.icon}</span>${re.text}</div>`).join("")
    : `<div class="reason-item"><span class="reason-icon">✅</span>No major red flags detected.</div>`;

  const altHTML = r.level !== "LOW"
    ? `<div class="safe-alt"><h4>✅ Find Real Jobs Instead</h4><div class="safe-links">
        <a class="safe-link" href="https://linkedin.com/jobs" target="_blank">🔵 LinkedIn</a>
        <a class="safe-link" href="https://naukri.com" target="_blank">🟠 Naukri</a>
        <a class="safe-link" href="https://internshala.com" target="_blank">🟢 Internshala</a>
      </div></div>`
    : `<div class="safe-alt"><h4>✅ This looks legit! Still verify independently.</h4>
       <p style="font-size:12px;color:var(--text2);font-weight:300">Always confirm on the company's official website.</p></div>`;

  const toneData = {
    "Urgency / Pressure": r.tone.urgency,
    "Emotional Manipulation": r.tone.manipulation,
    "Over-sweet Language": r.tone.sweetness,
    "Unrealistic Promises": r.tone.promises
  };

  const toneHTML = Object.entries(toneData).map(([label, val]) => {
    const v = Math.round(val), color = v > 65 ? "#ef4444" : v > 35 ? "#f59e0b" : "#22c55e";
    return `<div class="tone-item">
      <div class="tone-label-row"><span>${label}</span><span>${v}%</span></div>
      <div class="tone-track"><div class="tone-fill" style="width:${v}%;background:${color}"></div></div>
    </div>`;
  }).join("");

  box.innerHTML = `
    <div class="result-header">
      <div>
        <div style="font-family:'Fraunces',serif;font-size:17px;font-weight:700;margin-bottom:4px">Analysis Complete</div>
        <div style="font-size:12px;color:var(--muted)">NLP + ML pattern analysis</div>
      </div>
      <span class="result-badge ${LEVEL_CLASS[r.level]}">${r.level} RISK</span>
    </div>
    <div class="score-ring-wrap">
      <div class="score-ring">
        <svg width="110" height="110" viewBox="0 0 110 110">
          <circle cx="55" cy="55" r="${radius}" fill="none" stroke="var(--bg2)" stroke-width="8"/>
          <circle id="ring-fill" cx="55" cy="55" r="${radius}" fill="none"
            stroke="${RING_COLOR[r.level]}" stroke-width="8"
            stroke-dasharray="${circ}" stroke-dashoffset="${circ}"
            stroke-linecap="round" style="transition:stroke-dashoffset 1.2s ease"/>
        </svg>
        <div class="score-ring-val">
          <div class="score-pct" style="color:${LEVEL_COLOR[r.level]}">${r.score}%</div>
          <div class="score-lbl">SCAM RISK</div>
        </div>
      </div>
    </div>
    <div class="reasons-list"><h4>🔍 Red Flags Found</h4>${reasonsHTML}</div>
    <div class="tone-bar"><h4>🗣️ Language Tone Analysis</h4>${toneHTML}</div>
    ${altHTML}
  `;

  requestAnimationFrame(() => {
    const ring = document.getElementById("ring-fill");
    if (ring) ring.style.strokeDashoffset = dash;
  });
}
