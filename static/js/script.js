const chatWindow = document.getElementById("chat-window");
const chatForm = document.getElementById("chat-form");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const suggestions = document.getElementById("suggestions");

function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function addUserMessage(text) {
  const el = document.createElement("div");
  el.className = "message user";
  el.innerHTML = `
    <div class="avatar user-avatar">You</div>
    <div class="bubble">${escapeHtml(text)}</div>
  `;
  chatWindow.appendChild(el);
  scrollToBottom();
}

function addBotMessage(answer, matched, matchedQuestion, score) {
  const el = document.createElement("div");
  el.className = "message bot";

  let metaHtml = "";
  if (matched) {
    metaHtml = `<div class="match-meta">Matched: "${escapeHtml(matchedQuestion)}" · similarity ${(score * 100).toFixed(0)}%</div>`;
  } else {
    metaHtml = `<div class="match-meta no-match">No confident match found</div>`;
  }

  el.innerHTML = `
    <div class="avatar bot-avatar">Q</div>
    <div class="bubble">
      ${escapeHtml(answer)}
      ${metaHtml}
    </div>
  `;
  chatWindow.appendChild(el);
  scrollToBottom();
}

function addTypingIndicator() {
  const el = document.createElement("div");
  el.className = "message bot";
  el.id = "typing-indicator";
  el.innerHTML = `
    <div class="avatar bot-avatar">Q</div>
    <div class="bubble">
      <div class="typing-dots"><span></span><span></span><span></span></div>
    </div>
  `;
  chatWindow.appendChild(el);
  scrollToBottom();
}

function removeTypingIndicator() {
  const el = document.getElementById("typing-indicator");
  if (el) el.remove();
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

async function sendMessage(message) {
  addUserMessage(message);
  userInput.value = "";
  sendBtn.disabled = true;
  addTypingIndicator();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await res.json();
    removeTypingIndicator();

    if (res.ok) {
      addBotMessage(data.answer, data.matched, data.matched_question, data.score);
    } else {
      addBotMessage("Something went wrong. Please try again.", false, null, 0);
    }
  } catch (err) {
    removeTypingIndicator();
    addBotMessage("Could not reach the server. Please try again.", false, null, 0);
  } finally {
    sendBtn.disabled = false;
    userInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const message = userInput.value.trim();
  if (!message) return;
  sendMessage(message);
});

suggestions.addEventListener("click", (e) => {
  if (e.target.classList.contains("chip")) {
    const question = e.target.getAttribute("data-question");
    sendMessage(question);
  }
});

userInput.focus();
