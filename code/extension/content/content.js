// content/content.js

let lastResult = null;

// 🚀 Send text to background script proxy instead of fetching directly
async function classifyText(text) {
    if (!text.trim()) return null;

    // 👇 ADD THIS LINE HERE
    console.log("TEXT BEING SENT TO BACKEND:", JSON.stringify(text));

    return new Promise((resolve, reject) => {
        chrome.runtime.sendMessage(
            { type: "FETCH_PREDICT", text, use_sections: false },
            (response) => {
                if (response?.success) {
                    const data = response.data;

                    // 👇 ALSO ADD THIS
                    console.log("BACKEND RESPONSE:", data);

                    lastResult = data;

                    chrome.runtime.sendMessage({
                        type: "RISK_UPDATE",
                        data: data
                    });

                    resolve(data);
                } else {
                    console.error("API call failed:", response?.error);
                    reject(new Error(response?.error || "Unknown error"));
                }
            }
        );
    });
}

// Handle input events on text fields and contenteditable elements
async function handleInputEvent(event) {
    const input = event.target;
    const text = input.value !== undefined ? input.value : input.textContent;
    if (!text.trim()) {
        if (typeof removeHighlights === "function") removeHighlights(input);
        chrome.runtime.sendMessage({ type: "RISK_UPDATE", data: null });
        lastResult = null;
        return;
    }
    const result = await classifyText(text);
    // Only highlight if model predicts risk
    if (
        result &&
        result.prediction === "risk" &&
        result.important_tokens &&
        typeof highlightTokens === 'function'
    ) {
        highlightTokens(input, result.important_tokens, result);
    } else {
        // Remove highlights if not risk
        if (typeof removeHighlights === "function") removeHighlights(input);
    }
}

// Attach listeners to inputs, textareas, and contenteditable elements
function attachListeners() {
    const inputs = document.querySelectorAll(
        'input[type="text"], textarea, [contenteditable="true"]'
    );

    inputs.forEach(input => {
        input.removeEventListener("input", handleInputEvent);
        input.addEventListener("input", handleInputEvent);
    });
}

// Observe DOM for dynamically added inputs
const observer = new MutationObserver(attachListeners);
observer.observe(document.body, { childList: true, subtree: true });

// Initial attachment
attachListeners();

// Respond to popup requests for last classification
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.type === "GET_LAST_RESULT") {
        sendResponse(lastResult);
    }
});