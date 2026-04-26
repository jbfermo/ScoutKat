import React from "react";
function ConfidenceBox({ confidence }) {
  return (
    <div className="components-box">
      <div>
        Confidence Level: <strong>{(confidence * 100).toFixed(1)}%</strong>
      </div>
    </div>
  );
}

export default ConfidenceBox;