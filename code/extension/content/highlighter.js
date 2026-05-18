
//entry point for highlighting tokens in input based on the classif results from bg script
function highlightTokens(input, tokens, classificationResult) {
    removeHighlights(input);

    if (!tokens || tokens.length === 0) return;

    injectStyles();

    if (
        input.tagName === "INPUT" ||
        input.tagName === "TEXTAREA" ||
        input.isContentEditable
    ) {
        highlightOverlay(input, tokens, classificationResult);
    }
}


// universal overlay function that works for inputs, textareas, and contenteditable elements
function highlightOverlay(input, tokens, classificationResult) {
    if (!document.body.contains(input)) return;

    const text =
        input.value !== undefined
            ? input.value
            : input.textContent || "";

    if (!text.trim()) return;

    // convert different token formats to [token, score] pairs
    let tokenArray = [];
    
    if (Array.isArray(tokens)) {
        tokens.forEach(item => {
            if (Array.isArray(item) && item.length >= 2) {
                // Format: [token, score]
                tokenArray.push([item[0], item[1]]);
            } else if (item && typeof item === 'object' && item.token) {
                // Format: {token, score, direction}
                tokenArray.push([item.token, item.score]);
            }
        });
    } else if (tokens && typeof tokens === 'object') {
        // Format: {token1: score1, token2: score2}
        tokenArray = Object.entries(tokens).map(([token, score]) => [token, parseFloat(score)]);
    }

    if (!Array.isArray(tokenArray) || tokenArray.length === 0) {
        return;
    }

    const safeTokens = tokenArray
        .filter(([t]) => t && t.trim())
        .sort((a, b) => b[0].length - a[0].length);

    if (!safeTokens.length) return;

    const escaped = safeTokens.map(([t]) =>
        t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
    );

    const regex = new RegExp(`\\b(${escaped.join("|")})\\b`, "gi");

    const highlightedHTML = text.replace(regex, (match) => {
        const tokenObj = safeTokens.find(
            ([t]) => t.toLowerCase() === match.toLowerCase()
        );
        if (!tokenObj) return match;

        const score = tokenObj[1];
        const cls =
            score >= 0.5 ? "risk-high-token" : "risk-low-token";

        return `<span class="${cls}" data-token="${match}" data-score="${score}">${match}</span>`;
    });

    // remove old overlay
    let overlay = input._riskOverlay;
    if (overlay) overlay.remove();

    overlay = document.createElement("div");
    overlay.className = "risk-overlay";
    overlay.innerHTML = highlightedHTML.replace(/\n/g, "<br>");

    document.body.appendChild(overlay);
    input._riskOverlay = overlay;

    positionOverlay(input, overlay);
    syncScroll(input, overlay);

    // handling token clicks
    overlay.addEventListener("click", (e) => {
        const t = e.target;
        if (
            t.classList.contains("risk-high-token") ||
            t.classList.contains("risk-low-token")
        ) {
            chrome.runtime.sendMessage({
                type: "TOKEN_CLICKED",
                payload: {
                    clickedToken: t.dataset.token,
                    tokenScore: t.dataset.score,
                    fullClassification: classificationResult
                }
            });
        }
    });
}

 // for positioning the overlay exactly on top of the input
function positionOverlay(input, overlay) {
    const rect = input.getBoundingClientRect();
    const s = getComputedStyle(input);

    overlay.style.position = "fixed";
    overlay.style.top = rect.top + "px";
    overlay.style.left = rect.left + "px";
    overlay.style.width = rect.width + "px";
    overlay.style.height = rect.height + "px";

    //alignment fixing
    overlay.style.boxSizing = s.boxSizing;
    overlay.style.padding = s.padding;
    overlay.style.border = s.border;
    overlay.style.margin = s.margin;

    overlay.style.font = s.font;
    overlay.style.letterSpacing = s.letterSpacing;
    overlay.style.wordSpacing = s.wordSpacing;
    overlay.style.textTransform = s.textTransform;
    overlay.style.textIndent = s.textIndent;
    overlay.style.textAlign = s.textAlign;
    overlay.style.lineHeight = s.lineHeight;

    overlay.style.fontKerning = s.fontKerning;
    overlay.style.fontFeatureSettings = s.fontFeatureSettings;
    overlay.style.fontVariant = s.fontVariant;
    overlay.style.fontWeight = s.fontWeight;
    overlay.style.fontSize = s.fontSize;
    overlay.style.fontFamily = s.fontFamily;
    overlay.style.tabSize = s.tabSize;

    overlay.style.direction = s.direction;
    overlay.style.unicodeBidi = s.unicodeBidi;
    
    // additional properties for better alignment
    overlay.style.WebkitFontSmoothing = s.WebkitFontSmoothing;
    overlay.style.MozOsxFontSmoothing = s.MozOsxFontSmoothing;
    overlay.style.textRendering = s.textRendering;
    overlay.style.transform = s.transform;

    overlay.style.whiteSpace = "pre-wrap";
    overlay.style.wordBreak = "break-word";
    overlay.style.overflowWrap = "break-word";

    overlay.style.background = "transparent";
    overlay.style.pointerEvents = "none";
}


// syncing the scroll of the overlay with the input, and positioning window scroll to handle dynamic pages
function syncScroll(input, overlay) {
    input.addEventListener("scroll", () => {
        overlay.scrollTop = input.scrollTop;
        overlay.scrollLeft = input.scrollLeft;
    });

    window.addEventListener("scroll", () => {
        positionOverlay(input, overlay);
    });
}


 //styling injection for highlights and overlay
function injectStyles() {
    if (document.getElementById("risk-detector-styles")) return;

    const style = document.createElement("style");
    style.id = "risk-detector-styles";
    style.textContent = `
        .risk-overlay {
            color: transparent;
            background: transparent;
            z-index: 2147483647 !important; /* max safe z-index */
            position: fixed !important;
            pointer-events: none;
        }

        .risk-overlay span {
            color: transparent;
            pointer-events: auto;
            cursor: pointer;
        }

        .risk-high-token {
            background-color: rgba(255, 0, 0, 0.3) !important;
            border-bottom: 2px solid red !important;
            padding-bottom: 1px;
        }

        .risk-low-token {
            background-color: rgba(255, 165, 0, 0.2) !important;
            border-bottom: 1.5px solid orange !important;
            padding-bottom: 1px;
        }

        input:focus,
        textarea:focus {
            outline: none !important;
            box-shadow: none !important;
        }
    `;
    document.head.appendChild(style);
}


// cleanup function to remove highlights and overlays
function removeHighlights(input) {
    if (input && input._riskOverlay) {
        input._riskOverlay.remove();
        input._riskOverlay = null;
    } else {
        document
            .querySelectorAll(".risk-overlay")
            .forEach((el) => el.remove());
    }
}