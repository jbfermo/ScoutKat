document.addEventListener("DOMContentLoaded", () => {
    const summary = document.getElementById("risk-summary");

    // Request last result from content script
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        if (!tabs || !tabs[0]) return;

        chrome.tabs.sendMessage(
            tabs[0].id,
            { type: "GET_LAST_RESULT" },
            (response) => {
                if (response) {
                    displayResult(response);
                } else {
                    summary.textContent =
                        "Monitoring text fields... (Type in a text field to see results)";
                }
            }
        );
    });

    // Listen for updates from content/background
    chrome.runtime.onMessage.addListener((request) => {
        if (request.type === "RISK_UPDATE") {
            displayResult(request.data);
        }

        if (request.type === "TOKEN_CLICKED") {
            showTokenDetails(request.payload);
        }
    });
});

function displayResult(data) {
    const summary = document.getElementById("risk-summary");

    if (!data) {
        summary.innerHTML = `<p>No text analyzed yet.</p>`;
        return;
    }

    const isRisk = data.prediction === "risk";
    const color = isRisk ? "#d32f2f" : "#388e3c";

    summary.innerHTML = `
        <div style="color: ${color}; font-weight: bold; margin-bottom: 10px;">
            ${data.assessment_level}
        </div>
        <div style="font-size: 12px; margin-bottom: 5px;">
            Prediction: <strong>${data.prediction.toUpperCase()}</strong>
        </div>
        <div style="font-size: 12px; margin-bottom: 10px;">
            Confidence: <strong>${(data.confidence * 100).toFixed(1)}%</strong>
        </div>
        <div style="font-size: 11px; color: #666;">
            <strong>Key tokens detected:</strong><br>
            ${data.important_tokens
                .slice(0, 10)
                .map(t => `"${t[0].trim()}" (${t[1].toFixed(3)})`)
                .join(", ")}
        </div>
        <div id="token-details"></div>
    `;
}

function showTokenDetails(payload) {
    const details = document.getElementById("token-details");
    if (!details) return;

    details.innerHTML = `
        <hr style="margin: 10px 0;">
        <div style="font-size: 12px;">
            <strong>Clicked High-Risk Token:</strong><br>
            "${payload.token}"
        </div>
        <div style="font-size: 11px; margin-top: 5px;">
            Importance score: <strong>${parseFloat(payload.score).toFixed(3)}</strong>
        </div>
        <div style="font-size: 11px; color: #666; margin-top: 5px;">
            This token strongly influenced the risk prediction.
        </div>
    `;
}   