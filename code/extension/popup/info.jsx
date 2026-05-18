import React from "react";

//informational page for non expert users to understand the tool and how to use it
const InfoPage = () => (
  <div>
    <div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center", marginBottom: "15px" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>What is ScoutKat?</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          ScoutKat is a browser extension that checks the privacy risk of your social media text using AI. It shows a risk score, highlights key words using SHAP (explainable AI), and optionally gives a natural language explanation of the result.
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>The Goal</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          The ultimate goal is for user to better understand potential privacy risks and make informed decisions before posting online, and this tool makes it easier for users to identify these risks.
        </div>
      </div>      
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>How to Use</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
         Type in any monitored text field to get instant feedback. Click the info button anytime to revisit this page.
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>Understanding Important Tokens</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          The "Important Tokens" section shows words that influenced the AI's decision. Each token has a direction label <strong>[risk]</strong> or <strong>[safe]</strong> indicating which way it votes:
          <br />
          <br />
          <strong>[risk]</strong> — pushes toward a risk prediction (e.g. names, locations, dates)
          <br />
          <strong>[safe]</strong> — pushes toward a safe prediction (e.g. generic words)
          <br />
           A <strong>Safe</strong> result can still have <strong>[risk]</strong> tokens if other context outweighed them. Larger numbers mean stronger influence.
        </div>
      </div>
      {/* <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>About SHAP</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          SHAP (SHapley Additive exPlanations) is a method from machine learning that explains which features (words) are most important to the AI's prediction. It helps make the AI's decision transparent and understandable.
        </div>
      </div> */}
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>AI Explanation (Optional)</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
           Toggle "AI Explanation" for a natural language summary of why certain tokens matter. This may take extra seconds to generate.
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center", borderColor: "#ff9800", borderWidth: "2px" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px", color: "#ff0000" }}>LLM Disclaimer</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          When enabled, important tokens are sent to a local LLM (Ollama) running on your device, so your data never leaves your machine.
          <br />
          <br />
          <strong>Important:</strong> The tokens sent represent only the words that influenced the risk assessment, not your entire text. However, you should be aware that we recommend disabling AI Explanation if you prefer zero processing of your text patterns by any LLM component.
        </div>
      </div>
    </div>
  </div>
);

export default InfoPage;
