/* ======================================================
   ENTRY POINT
====================================================== */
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

/* ======================================================
   UNIVERSAL OVERLAY HIGHLIGHTING
====================================================== */
function highlightOverlay(input, tokens, classificationResult) {
    if (!document.body.contains(input)) return;

    const text =
        input.value !== undefined
            ? input.value
            : input.textContent || "";

    if (!text.trim()) return;

    const safeTokens = tokens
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

    // Remove old overlay
    let overlay = input._riskOverlay;
    if (overlay) overlay.remove();

    overlay = document.createElement("div");
    overlay.className = "risk-overlay";
    overlay.innerHTML = highlightedHTML.replace(/\n/g, "<br>");

    document.body.appendChild(overlay);
    input._riskOverlay = overlay;

    positionOverlay(input, overlay);
    syncScroll(input, overlay);

    // Click handling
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

/* ======================================================
   POSITIONING (CRITICAL FIX)
====================================================== */
function positionOverlay(input, overlay) {
    const rect = input.getBoundingClientRect();
    const s = getComputedStyle(input);

    overlay.style.position = "fixed";
    overlay.style.top = rect.top + "px";
    overlay.style.left = rect.left + "px";
    overlay.style.width = rect.width + "px";
    overlay.style.height = rect.height + "px";

    // ----- CRITICAL ALIGNMENT FIX -----

    overlay.style.boxSizing = s.boxSizing;
    overlay.style.padding = s.padding;
    overlay.style.border = s.border;

    overlay.style.font = s.font;
    overlay.style.letterSpacing = s.letterSpacing;
    overlay.style.textTransform = s.textTransform;
    overlay.style.textIndent = s.textIndent;
    overlay.style.textAlign = s.textAlign;
    overlay.style.lineHeight = s.lineHeight;

    overlay.style.fontKerning = s.fontKerning;
    overlay.style.fontFeatureSettings = s.fontFeatureSettings;
    overlay.style.tabSize = s.tabSize;

    overlay.style.direction = s.direction;
    overlay.style.unicodeBidi = s.unicodeBidi;

    overlay.style.whiteSpace = "pre-wrap";
    overlay.style.wordBreak = "break-word";
    overlay.style.overflowWrap = "break-word";

    overlay.style.background = "transparent";
    overlay.style.pointerEvents = "none";
}

/* ======================================================
   SCROLL SYNC
====================================================== */
function syncScroll(input, overlay) {
    input.addEventListener("scroll", () => {
        overlay.scrollTop = input.scrollTop;
        overlay.scrollLeft = input.scrollLeft;
    });

    window.addEventListener("scroll", () => {
        positionOverlay(input, overlay);
    });
}

/* ======================================================
   STYLES
====================================================== */
function injectStyles() {
    if (document.getElementById("risk-detector-styles")) return;

    const style = document.createElement("style");
    style.id = "risk-detector-styles";
    style.textContent = `
        .risk-high-token {
            text-decoration: underline;
            text-decoration-color: red !important;;
            text-decoration-thickness: 2px;
            text-underline-offset: 3px;
        }

        .risk-low-token {
            text-decoration: underline;
            text-decoration-color: orange;
            text-decoration-thickness: 1.5px;
            text-underline-offset: 3px;
        }

        .risk-overlay {
            color: transparent;
            background: transparent;
            z-index: 2147483647 !important; /* max safe z-index */
        }

        .risk-overlay span {
            color: transparent;
            pointer-events: auto;
        }

        input:focus,
        textarea:focus {
            outline: none !important;
            box-shadow: none !important;
        }
    `;
    document.head.appendChild(style);
}

/* ======================================================
   CLEANUP
====================================================== */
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