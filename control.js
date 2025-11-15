// ===================== control.js =====================
// Handles mic status updates, chat box, backend communication, and PIN modal.

// 🔹 Exposed function from Python -> update mic status GUI
eel.expose(DisplayMessage);
function DisplayMessage(msg) {
  console.log("Mic Status:", msg);

  const status = document.getElementById("mic-status");
  if (status) {
    status.innerText = msg;

    if (msg.toLowerCase().includes("listening")) {
      status.style.color = "yellow";
    } else if (msg.toLowerCase().includes("recognizing")) {
      status.style.color = "cyan";
    } else if (msg.toLowerCase().includes("you said")) {
      status.style.color = "lime";
    } else {
      status.style.color = "#00FF00"; // default green
    }
  } else {
    console.log("No mic-status element, fallback log:", msg);
  }
}

// 🔹 Show full AI response in a styled chat box
eel.expose(ShowFullResponse);
function ShowFullResponse(text) {
  console.log("Full Response:", text);

  let chatBox = document.getElementById("chat-box");
  if (!chatBox) {
    chatBox = document.createElement("div");
    chatBox.id = "chat-box";
    chatBox.style.cssText =
      "margin:20px; padding:10px; background:#111; max-height:400px;" +
      "overflow-y:auto; border:1px solid #0f0; border-radius:8px;" +
      "font-family:sans-serif;";
    document.body.appendChild(chatBox);
  }

  // Assistant bubble
  const msgDiv = document.createElement("div");
  msgDiv.style.cssText =
    "background:#0a0; color:#fff; padding:10px 14px; margin:6px;" +
    "border-radius:12px; max-width:75%; text-align:left;";
  msgDiv.innerText = text;

  chatBox.appendChild(msgDiv);
  chatBox.scrollTop = chatBox.scrollHeight;
}

// 🔹 Show Generated Code section (new)
eel.expose(ShowGeneratedCode);
function ShowGeneratedCode(path) {
  console.log("Generated code path:", path);

  let area = document.getElementById("generated-code-area");
  if (!area) {
    // container
    area = document.createElement("div");
    area.id = "generated-code-area";
    area.style.cssText =
      "margin:20px; padding:10px; background:#111; max-height:250px;" +
      "overflow-y:auto; border:1px solid #00f; border-radius:8px;" +
      "font-family:monospace;";

    // header label
    const label = document.createElement("h4");
    label.innerText = "💻 Generated Code Files:";
    label.style.cssText = "color:#0ff; margin-left:20px;";

    document.body.appendChild(label);
    document.body.appendChild(area);
  }

  // Add clickable link to file
  const link = document.createElement("a");
  link.href = "#";
  link.innerText = path.split(/[\\/]/).pop(); // show filename only
  link.style.cssText =
    "display:block; color:#0ff; margin:4px; text-decoration:underline;";

  link.onclick = () => {
    eel.DisplayMessage(`📂 Opening ${path}`);
    window.open(path);
  };

  area.prepend(link);
}

// 🔹 Add user messages (when user types or speaks)
function AddUserMessage(text) {
  let chatBox = document.getElementById("chat-box");
  if (!chatBox) {
    chatBox = document.createElement("div");
    chatBox.id = "chat-box";
    chatBox.style.cssText =
      "margin:20px; padding:10px; background:#111; max-height:400px;" +
      "overflow-y:auto; border:1px solid #0f0; border-radius:8px;" +
      "font-family:sans-serif;";
    document.body.appendChild(chatBox);
  }

  const userDiv = document.createElement("div");
  userDiv.style.cssText =
    "background:#222; color:#0f0; padding:10px 14px; margin:6px;" +
    "border-radius:12px; max-width:75%; text-align:right; margin-left:auto;";
  userDiv.innerText = text;

  chatBox.appendChild(userDiv);
  chatBox.scrollTop = chatBox.scrollHeight;
}

// 🔹 Start voice recognition + send query to backend
function startVoiceRecognition() {
  eel.allCommandsVoice()((reply) => {
    console.log("🎙️ Backend reply (voice):", reply);
    if (reply) {
      if (reply.text) {
        ShowFullResponse(reply.text);
      } else if (reply.path) {
        ShowFullResponse(`✅ File created: ${reply.path}`);
      } else {
        ShowFullResponse("⚠️ No response text returned (voice).");
      }
    }
  });
}

// 🔹 Handle text input from user
document.getElementById("userInput").addEventListener("keypress", function (e) {
  if (e.key === "Enter") {
    const query = this.value.trim();
    if (query) {
      AddUserMessage(query);

      eel.allCommands(query)((reply) => {
        console.log("⌨️ Backend reply (text):", reply);
        if (reply) {
          if (reply.text) {
            ShowFullResponse(reply.text);
          } else if (reply.path) {
            ShowFullResponse(`✅ File created: ${reply.path}`);
          } else {
            ShowFullResponse("⚠️ No response text returned (text).");
          }
        }
      });

      this.value = "";
      this.focus();
    }
  }
});

// ================== PIN HANDLING ==================

// Called by backend to show modal
eel.expose(requestPinFromUser);
function requestPinFromUser() {
  document.getElementById("pinInput").value = "";
  const modal = new bootstrap.Modal(document.getElementById("pinModal"));
  modal.show();
}

// Handle PIN submission
document.getElementById("submitPinBtn").addEventListener("click", () => {
  const pin = document.getElementById("pinInput").value;
  if (pin.length === 4) {
    eel.submit_pin(pin);
    const modal = bootstrap.Modal.getInstance(document.getElementById("pinModal"));
    modal.hide();
    eel.DisplayMessage("✅ PIN submitted");
  } else {
    alert("Please enter a 4-digit PIN");
  }
});

// ------------------ Business Dashboard (Live) ------------------

eel.expose(ShowBusinessDashboard);
function ShowBusinessDashboard(data) {
  try {
    const marketBox = document.getElementById("market-box");
    const newsBox = document.getElementById("news-box");

    if (!marketBox || !newsBox) return;

    // Build left (indices)
    let leftHtml = `<h5 style="margin:6px 0 8px 0;">📈 Market Indices</h5>`;
    const idx = data.indices || {};
    const order = ["Sensex", "Nifty50", "Bankex", "FinNifty", "DowJones"];
    order.forEach((key) => {
      const v = idx[key] || { value: "N/A", change: "N/A" };
      const up = String(v.change || "").trim().startsWith("+");
      leftHtml += `
        <div style="display:flex;justify-content:space-between;padding:6px 4px;border-bottom:1px solid rgba(0,255,255,0.05);">
          <div style="font-weight:600;">${key}</div>
          <div style="text-align:right;">
            <div style="font-family:monospace">${v.value}</div>
            <div style="font-size:12px;color:${up ? "lime" : "salmon"}">${v.change}</div>
          </div>
        </div>`;
    });

    // ✅ IST TIME FIX (India Time)
    // Parse the backend timestamp (UTC) into a Date object, then format into IST.
    const utcDate = new Date(data.timestamp || Date.now());
    const istTime = utcDate.toLocaleTimeString("en-IN", {
      timeZone: "Asia/Kolkata",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });

    leftHtml += `<div style="font-size:11px;margin-top:6px;color:#88f">Updated (IST): ${istTime}</div>`;
    marketBox.innerHTML = leftHtml;

    // Build right (news)
    let rightHtml = `<h5 style="margin:6px 0 8px 0;">📰 Business Headlines</h5>`;
    const news = data.news || [];
    if (news.length === 0) {
      rightHtml += `<div style="padding:6px;color:#ccc">No headlines available.</div>`;
    } else {
      rightHtml += `<ul style="padding-left:18px;margin:0 0 6px 0;">${news
        .map((n) => `<li style="margin:6px 0;color:#ddd">${n}</li>`)
        .join("")}</ul>`;
    }
    newsBox.innerHTML = rightHtml;
  } catch (e) {
    console.error("ShowBusinessDashboard error:", e);
  }
}

// Periodic fetcher: polls backend for live data.
// Indices update frequency (recommended): 5 seconds.
(function startBusinessPolling() {
  const indicesIntervalMs = 5000; // 5 seconds

  // First immediate call
  try {
    eel.fetch_market_data()(function (data) {
      ShowBusinessDashboard(data);
    });
  } catch (e) {
    console.error("Initial fetch_market_data call failed:", e);
  }

  // Repeated polling
  setInterval(() => {
    try {
      eel.fetch_market_data()(function (data) {
        ShowBusinessDashboard(data);
      });
    } catch (e) {
      console.error("fetch_market_data call failed:", e);
    }
  }, indicesIntervalMs);
})();
