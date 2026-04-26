chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {

    if (message.type === "FETCH_PREDICT") {
        fetch("http://127.0.0.1:8000/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                text: message.text,
                use_sections: message.use_sections || false
            })
        })
        .then(async res => {
            const text = await res.text(); // read raw text
            try {
                const data = JSON.parse(text); // parse JSON
                sendResponse({ success: true, data });
            } catch (err) {
                sendResponse({ success: false, error: `Invalid JSON from server: ${text}` });
            }
        })
        .catch(err => sendResponse({ success: false, error: err.message }));

        return true; // keep async
    }

    if (message.type === "TOKEN_CLICKED") {
        const { clickedToken, tokenScore, fullClassification } = message.payload;
        chrome.storage.local.set({ clickedToken, tokenScore, fullClassification });
        chrome.action.openPopup();
    }
});