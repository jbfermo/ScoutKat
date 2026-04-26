import React from "react";

//combines the risk level and confidence level into a single side-by-side display for better UX
function RiskAndConfidence({ riskLevel, confidence }) {
  const riskClass =
    riskLevel === "High Risk"
      ? "risk-classification high"
      : riskLevel === "Medium Risk"
      ? "risk-classification medium"
      : "risk-classification low"; // Default to low for "Safe"

  return (
    <div className="side-by-side">
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center", marginBottom: "10px" }}>
        <div>Risk Level:</div>
        <div>
          <span className={riskClass}>{riskLevel}</span>
        </div>
      </div>
      <div className="components-box" style={{ fontWeight: "bold", textAlign: "center", marginBottom: "10px"}}>
        <div>Confidence Level:</div>
        <div style={{ fontSize: "20px" }}><strong>{(confidence * 100).toFixed(1)}%</strong></div>
      </div>
    </div>
  );
}

export default RiskAndConfidence;