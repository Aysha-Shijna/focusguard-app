const API_BASE = "http://127.0.0.1:5000/api";

let studyStarted = false;

// --- Start Study Session ---
async function startStudy() {
  if (studyStarted) return;
  try {
    const res = await fetch(`${API_BASE}/block_all`, { method: "POST" });
    if (res.ok) {
      studyStarted = true;
      document.getElementById("startBtn").disabled = true;
      alert("Study session started! Default websites are blocked.");
    } else {
      alert("Failed to start study session");
    }
  } catch (err) {
    console.error(err);
    alert("Error starting study session");
  }
}

// --- Add a new website ---
async function addWebsite() {
  const input = document.getElementById("siteInput");
  const site = input.value.trim();
  if (!site) return alert("Enter a website name!");

  try {
    const res = await fetch(`${API_BASE}/sites`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ site })
    });

    if (res.ok) {
      alert(`${site} added to block list`);
      input.value = "";
      loadViewTable();
    } else {
      const data = await res.json();
      alert(data.message || "Failed to add site");
    }
  } catch (err) {
    console.error(err);
    alert("Error adding site");
  }
}

// --- Remove a website ---
async function removeWebsite(site) {
  if (!confirm(`Unblock ${site}?`)) return;

  try {
    const res = await fetch(`${API_BASE}/sites/${encodeURIComponent(site)}`, {
      method: "DELETE"
    });

    if (res.ok) {
      alert(`${site} removed`);
      loadViewTable();
    } else {
      const data = await res.json();
      alert(data.message || "Failed to remove site");
    }
  } catch (err) {
    console.error(err);
    alert("Error removing site");
  }
}

// --- Unblock all & Quit ---
async function unblockAll() {
  if (!confirm("Are you sure you want to unblock all?")) return;

  try {
    const res = await fetch(`${API_BASE}/unblock_all`, { method: "POST" });
    if (res.ok) {
      // Navigate to summary page to show total session time
      window.location.href = "summary.html";
    } else {
      alert("Failed to unblock all sites");
    }
  } catch (err) {
    console.error(err);
    alert("Error unblocking all sites");
  }
}

// --- Load blocked sites for View page ---
async function loadViewTable() {
  const list = document.getElementById("siteList");
  if (!list) return;

  try {
    const res = await fetch(`${API_BASE}/sites`);
    const sites = await res.json();
    list.innerHTML = "";

    if (sites.length === 0) {
      list.innerHTML = "<p>No blocked websites.</p>";
      return;
    }

    sites.forEach(site => {
      const div = document.createElement("div");
      div.className = "site-card";
      div.innerHTML = `
        <span>${site}</span>
        <button class="btn small danger" onclick="removeWebsite('${site}')">Unblock</button>
      `;
      list.appendChild(div);
    });
  } catch (err) {
    console.error(err);
  }
}

// --- Load total focus time for Track page ---
async function loadTrackData() {
  const totalTimeElem = document.getElementById("totalBlocked");
  if (!totalTimeElem) return;

  try {
    const res = await fetch(`${API_BASE}/total_time`);
    const data = await res.json();
    totalTimeElem.textContent = data.total_time;
  } catch (err) {
    console.error(err);
    totalTimeElem.textContent = "00:00:00";
  }
}

// --- Initialize pages ---
window.onload = () => {
  loadViewTable();
  loadTrackData();
  // Update Track page timer every second
  setInterval(loadTrackData, 1000);
  // Disable start button if study already started
  const startBtn = document.getElementById("startBtn");
  if (startBtn && studyStarted) {
    startBtn.disabled = true;
  }
};
