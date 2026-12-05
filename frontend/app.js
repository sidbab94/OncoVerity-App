/* =========================================================
   OncoVerity frontend script
   This file handles page interactions and HTTP requests.

   Big-picture flow:
   1. The user submits the form.
   2. Their message is shown immediately in the chat log.
   3. The message is sent to the FastAPI `/chat` endpoint.
   4. The returned `reply` is shown as an assistant message.

   You can change the visual design mostly in styles.css.
   You can change request/response handling in this file.
   ========================================================= */

// Use a same-origin path. This works during local development with separate
// frontend/backend servers if proxied, and in the combined Docker image.
const API_URL = "/chat";

// DOM references used throughout the script.
// This app uses plain JavaScript, with no framework.
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatLog = document.getElementById("chatLog");
const status = document.getElementById("status");
const sendButton = document.getElementById("sendButton");

// Fail early if the HTML structure changed and references are missing.
if (!chatForm || !messageInput || !chatLog || !status || !sendButton) {
  throw new Error("Frontend could not find all required HTML elements.");
}

/* =========================================================
   Form submit handler
   Runs when the user clicks Send or presses Enter in the input.
   ========================================================= */
chatForm.addEventListener("submit", async (event) => {
  // Stop the browser's default page reload behavior.
  event.preventDefault();

  // Read and clean the user input.
  const message = messageInput.value.trim();
  if (!message) {
    status.textContent = "Type a message before sending.";
    return;
  }

  // Show the user's message right away, before the network request.
  appendMessage("user", message);

  // Disable inputs while one request is active.
  setBusy(true);
  status.textContent = "Waiting for OncoVerity...";

  try {
    // Send the message to FastAPI as JSON.
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        user_id: "browser-user",
      }),
    });

    // fetch only rejects on network problems, so check HTTP status manually.
    if (!response.ok) {
      throw new Error(`Backend returned ${response.status}`);
    }

    // Backend returns an object like:
    // { reply: "...", status: "...", sources: [...] }
    const data = await response.json();

    // Render the backend reply. Optional chaining prevents crashes.
    appendMessage("assistant", String(data.reply ?? "No reply text returned."));
    status.textContent = "Response received.";
  } catch (error) {
    // Show a user-friendly error instead of exposing raw exception details.
    appendMessage(
      "assistant",
      "Could not reach the backend. Make sure FastAPI is running on http://127.0.0.1:8000."
    );
    status.textContent = error instanceof Error ? error.message : "Unknown error";
  } finally {
    // Always restore the composer, even when the request fails.
    setBusy(false);

    // Clear input and return focus so typing again is easy.
    messageInput.value = "";
    messageInput.focus();
  }
});

/* =========================================================
   Helper: appendMessage
   Creates one message bubble in the chat log.
   Parameters:
   - role: "user" or "assistant"
   - text: message text to display
   ========================================================= */
function appendMessage(role, text) {
  const message = document.createElement("div");
  message.className = `message ${role}`;

  if (role === "assistant" && window.marked && window.DOMPurify) {
    // 1. Marked turns the model's Markdown into normal HTML.
    // 2. DOMPurify removes any unsafe HTML before it is inserted.
    const renderedHTML = window.marked.parse(text, {
      gfm: true,       // GitHub-Flavored Markdown: tables, tasks, etc.
      breaks: true     // Convert single newlines into <br> as well.
    });
    message.innerHTML = window.DOMPurify.sanitize(renderedHTML, {
      USE_PROFILES: { html: true }
    });
  } else {
    // User messages and fallback mode stay as escaped plain text.
    message.textContent = text;
  }

  chatLog.appendChild(message);
  chatLog.scrollTop = chatLog.scrollHeight;
}

/* =========================================================
   Helper: setBusy
   Disables or re-enables the composer inputs.
   Parameters:
   - isBusy: true while a request is active
   ========================================================= */
function setBusy(isBusy) {
  sendButton.disabled = isBusy;
  messageInput.disabled = isBusy;
}
