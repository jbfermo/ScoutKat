import React from "react";

// function is responsible for displaying the risk level of the current page, with color coding for better UX
function RiskLevelBox({ prediction, assessment_level }) {
  const isRisk = prediction === "risk";
  const color = isRisk ? "#d32f2f" : "#388e3c";

  return (
    <div className="components-box" style={{ color: color, fontWeight: "bold", textAlign: "center", marginBottom: "10px" }}>
      <div>Risk Level:</div>
      <div>{assessment_level}</div>
    </div>
  );
}
export default RiskLevelBox;