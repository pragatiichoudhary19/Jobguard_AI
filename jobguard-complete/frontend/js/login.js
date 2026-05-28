// ============================================================
//  login.js — Login & Register (connected to Flask backend)
//  JobGuard AI
// ============================================================

const API_BASE = "http://localhost:5000/api";

function switchTab(tab) {
  document.getElementById("form-login").style.display    = tab === "login"    ? "block" : "none";
  document.getElementById("form-register").style.display = tab === "register" ? "block" : "none";
  const tabs = document.querySelectorAll(".login-tab");
  tabs[0].classList.toggle("active", tab === "login");
  tabs[1].classList.toggle("active", tab === "register");
}

async function doLogin() {
  const email    = document.getElementById("login-email")?.value.trim();
  const password = document.getElementById("login-pass")?.value;
  if (!email || !password) { alert("Please enter email and password."); return; }

  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    const data = await res.json();
    if (!res.ok) { alert(data.error || "Login failed"); return; }
    localStorage.setItem("jg_token", data.token);
    localStorage.setItem("jg_user",  JSON.stringify(data.user));
    window.location.href = "pages/home.html";
  } catch (err) {
    // Backend not running — demo mode
    console.warn("Backend offline, demo login");
    localStorage.setItem("jg_token", "demo-token");
    localStorage.setItem("jg_user",  JSON.stringify({ name: "Demo User", email }));
    window.location.href = "pages/home.html";
  }
}

async function doRegister() {
  const name     = document.getElementById("reg-name")?.value.trim();
  const email    = document.getElementById("reg-email")?.value.trim();
  const password = document.getElementById("reg-pass")?.value;
  if (!name || !email || !password) { alert("All fields are required."); return; }

  try {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password })
    });
    const data = await res.json();
    if (!res.ok) { alert(data.error || "Registration failed"); return; }
    localStorage.setItem("jg_token", data.token);
    localStorage.setItem("jg_user",  JSON.stringify(data.user));
    window.location.href = "pages/home.html";
  } catch (err) {
    console.warn("Backend offline, demo register");
    localStorage.setItem("jg_token", "demo-token");
    localStorage.setItem("jg_user",  JSON.stringify({ name, email }));
    window.location.href = "pages/home.html";
  }
}

document.addEventListener("keydown", e => { if (e.key === "Enter") doLogin(); });
