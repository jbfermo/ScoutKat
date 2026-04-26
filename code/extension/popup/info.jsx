import React from "react";

//informational page for non expert users to understand the tool and how to use it
const InfoPage = () => (
  <div>
    <div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center", marginBottom: "15px" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>What is ScoutKat?</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          ScoutKat is a browser extension that checks the potential privacy risk of text you type in social media posts. It uses an AI model to provide a risk score and confidence level for the prediction. To help users understand the result, the tool highlights words that influenced the AI’s decision using an explainable AI method called SHAP. These highlights do not necessarily mean the content is unsafe, but they may indicate parts of the text that could contribute to a privacy risk.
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
          Type in any monitored text field to see instant feedback. Click the info button for more details about the model and how to interpret the results.
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>Understanding Important Tokens</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          The "Important Tokens" section shows words that influenced the AI's decision:
          <br />
          <br />
          <strong>Positive values (+)</strong> — words that <strong>increase privacy risk</strong>
          <br />
          Example: "personal data", "identity", "location"
          <br />
          <br />
          <strong>Negative values (-)</strong> — words that <strong>decrease privacy risk</strong> (indicate safer content)
          <br />
          Example: "public", "general", "anonymous"
          <br />
          <br />
          <strong>Larger numbers</strong> = stronger influence on the decision
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center" }}>
        <div style={{ fontSize: "18px", marginBottom: "8px" }}>About SHAP</div>
        <div style={{ fontWeight: "normal", fontSize: "12px" }}>
          SHAP (SHapley Additive exPlanations) is a method from machine learning that explains which features (words) are most important to the AI's prediction. It helps make the AI's decision transparent and understandable.
        </div>
      </div>
    </div>
  </div>
);

export default InfoPage;
