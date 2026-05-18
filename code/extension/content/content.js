// content/content.js

let lastResult = null;
let lastClassifiedText = null;
let includeLLMExplanation = false;

// minimum length of trimmed text before sending to backend
const MIN_LENGTH_FOR_CLASSIFICATION = 15;

// load LLM preference on startup
chrome.storage.local.get(["includeLLMExplanation"], (result) => {
    if (result.includeLLMExplanation !== undefined) {
        includeLLMExplanation = result.includeLLMExplanation;
    }
});

// for sending text to background script proxy instead of fetching directly
async function classifyText(text) {
    if (!text.trim()) return null;

    // store the text for later re-classification if LLM preference changes
    lastClassifiedText = text;

    return new Promise((resolve, reject) => {
        chrome.runtime.sendMessage(
            { type: "FETCH_PREDICT", text, use_sections: false, include_llm_explanation: includeLLMExplanation },
            (response) => {
                if (response?.success) {
                    const data = response.data;

                    lastResult = data;

                    chrome.runtime.sendMessage({
                        type: "RISK_UPDATE",
                        data: data
                    });

                    resolve(data);
                } else {
                    reject(new Error(response?.error || "Unknown error"));
                }
            }
        );
    });
}

// for handling input events on text fields and contenteditable elements
function handleInputEvent(event) {
    const input = event.target;
    const text = input.value !== undefined ? input.value : input.textContent;

    if (!text.trim()) {
        // immediately remove highlights
        if (typeof removeHighlights === "function") {
            removeHighlights(input);
        }
        // remove all risk overlays on the page as a safety measure
        document.querySelectorAll(".risk-overlay").forEach((el) => el.remove());

        chrome.runtime.sendMessage({ type: "RISK_UPDATE", data: null });
        lastResult = null;

        // reset last classified text so retyping the same text will re-trigger classification
        input._lastClassifiedText = null;
        return;
    }

    // debounce classification so we only process after user pauses typing
    if (input._riskDebounceTimeout) {
        clearTimeout(input._riskDebounceTimeout);
    }

    input._riskDebounceTimeout = setTimeout(async () => {
        const latestText = input.value !== undefined ? input.value : input.textContent;
        const trimmedLatest = latestText.trim();

        if (!trimmedLatest) {
            return;
        }

        // avoid classifying very short fragments
        if (trimmedLatest.length < MIN_LENGTH_FOR_CLASSIFICATION) {
            return;
        }

        // avoid re-classifying the exact same text
        if (input._lastClassifiedText === trimmedLatest) {
            return;
        }

        try {
            const result = await classifyText(trimmedLatest);

            // remember what was last classified for this input, regardless of risk
            input._lastClassifiedText = trimmedLatest;

            // only highlight if model predicts risk
            if (
                result &&
                result.prediction === "risk" &&
                result.important_tokens &&
                typeof highlightTokens === 'function'
            ) {
                highlightTokens(input, result.important_tokens, result);
            } else {
                // remove highlights if not risk or if classification failed
                if (typeof removeHighlights === "function") removeHighlights(input);
            }
        } catch (error) {
            // error handling
        }
    }, 800); // wait 800ms after typing stops before classifying
}

// for attaching listeners to inputs, textareas, and contenteditable elements
function attachListeners() {
    const inputs = document.querySelectorAll(
        'input[type="text"], textarea, [contenteditable="true"]'
    );

    inputs.forEach(input => {
        input.removeEventListener("input", handleInputEvent);
        input.addEventListener("input", handleInputEvent);
    });
}

// for observing DOM for dynamically added inputs
const observer = new MutationObserver(attachListeners);
observer.observe(document.body, { childList: true, subtree: true });

// for initial attachment
attachListeners();

// for handling popup requests for last classification
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    try {
        if (request.type === "GET_LAST_RESULT") {
            sendResponse(lastResult);
            return true;
        }
        if (request.type === "LLM_PREFERENCE_CHANGED") {
            includeLLMExplanation = request.includeLLM;
            
            // if last classified text exists, re-classify with the new preference
            if (lastClassifiedText) {
                classifyText(lastClassifiedText).catch(error => {
                    // error handling
                });
            }
            
            sendResponse({ success: true });
            return true;
        }
    } catch (error) {
        sendResponse(null);
    }
});