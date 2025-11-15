let siriWave;

// Audio object for mic button click sound
const micButtonSound = new Audio("assets/audio/start_sound.mp3");

// Voice button: hide GUI and show Siri wave animation, play sound
document.getElementById("voiceBtn").addEventListener("click", () => {
  micButtonSound.play();

  document.querySelector(".hud-container").style.display = "none";
  document.querySelector(".ask-box").style.display = "none";

  const overlay = document.getElementById("siriwave-overlay");
  overlay.style.display = "flex";

  if (!siriWave) {
    siriWave = new SiriWave({
      container: document.getElementById("siri-container"),
      width: 640,
      height: 200,
      style: "ios9",
      autostart: true,
      speed: 0.2,
      amplitude: 1,
    });
  } else {
    siriWave.start();
  }

  // 🔹 Step 1: get text from mic (voice recognition only)
  eel.takeincommand()().then((spoken) => {
    console.log("Voice input:", spoken);

    if (spoken && spoken !== "repeat what you said") {
      DisplayMessage(`✅ Final: ${spoken}`);
      AddUserMessage(spoken);

      // 🔹 Step 2: send recognized text to backend for intent handling
      eel.allCommands(spoken)((reply) => {
        if (reply && reply.text) {
          ShowFullResponse(reply.text);
        } else {
          ShowFullResponse("⚠️ No reply from assistant");
        }
      });
    } else {
      ShowFullResponse("⚠️ Could not capture voice input");
    }
  });
});

// Clicking the overlay stops the wave and restores the GUI
document.getElementById("siriwave-overlay").addEventListener("click", () => {
  document.getElementById("siriwave-overlay").style.display = "none";
  document.querySelector(".hud-container").style.display = "";
  document.querySelector(".ask-box").style.display = "";
  if (siriWave) siriWave.stop();
});

// File input change event
document.getElementById("fileInput").addEventListener("change", (event) => {
  if (event.target.files.length > 0) {
    alert("📂 File selected: " + event.target.files[0].name);
  }
});

// ⚠️ Removed old userInput Enter handler (now in control.js)

// Save settings button event
document.getElementById("saveSettings").addEventListener("click", () => {
  const name = document.getElementById("assistantName").value || "Alfred";
  const theme = document.getElementById("themeSelect").value;
  const voiceEnabled = document.getElementById("voiceToggle").checked;

  alert(
    `✅ Settings Saved!\n\nAssistant: ${name}\nTheme: ${theme}\nVoice: ${
      voiceEnabled ? "Enabled" : "Disabled"
    }`
  );
});

// 🔹 Exposed function from Python to update UI
eel.expose(DisplayMessage);
function DisplayMessage(msg) {
  console.log("From Python:", msg);
  const status = document.getElementById("mic-status");
  if (status) {
    status.innerText = msg;
  } else {
    alert(msg); // fallback if element missing
  }
}
