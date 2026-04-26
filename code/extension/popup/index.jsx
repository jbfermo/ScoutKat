import React, { useState, useEffect } from "react";
import ReactDOM from "react-dom/client";
import "./popup.css";

function App() {
  const [data, setData] = useState(null);
  const [tokenDetails, setTokenDetails] = useState(null);

  useEffect(() => {
    // Get last result from content script
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs?.[0]) {
        chrome.tabs.sendMessage(
          tabs[0].id,
          { type: "GET_LAST_RESULT" },
          (response) => {
            if (response) setData(response);
          }
        );
      }
    });

    // Listen for updates
    chrome.runtime.onMessage.addListener((request) => {
      if (request.type === "RISK_UPDATE") {
        setData(request.data);
      }
      if (request.type === "TOKEN_CLICKED") {
        setTokenDetails(request.payload);
      }
    });
  }, []);

  if (!data) {
    return (
      <div>
        <h3>Privacy Risk Detector</h3>
        <p style={{ textAlign: "center", fontSize: "12px", color: "#666" }}>
          Monitoring text fields... (Type in a text field to see results)
        </p>
      </div>
    );
  }

  const isRisk = data.prediction === "risk";
  const color = isRisk ? "#d32f2f" : "#388e3c";

  return (
    <div>
      <h3>Privacy Risk Detector</h3>
      
      <div style={{ 
        color: color, 
        fontWeight: "bold", 
        marginBottom: "10px",
        textAlign: "center" 
      }}>
        {data.assessment_level}
      </div>

      <div style={{ fontSize: "12px", marginBottom: "5px" }}>
        Prediction: <strong>{data.prediction.toUpperCase()}</strong>
      </div>

      <div style={{ fontSize: "12px", marginBottom: "10px" }}>
        Confidence: <strong>{(data.confidence * 100).toFixed(1)}%</strong>
      </div>

      <div style={{ 
        fontSize: "11px", 
        color: "#666",
        background: "#f5f5f5",
        padding: "10px",
        borderRadius: "4px"
      }}>
        <strong>Key tokens detected:</strong><br />
        {data.important_tokens
          ?.slice(0, 10)
          .map((t, idx) => (
            <div key={idx}>
              "{t[0].trim()}" ({t[1].toFixed(3)})
            </div>
          ))}
      </div>

      {tokenDetails && (
        <div style={{ marginTop: "10px", fontSize: "11px" }}>
          <hr style={{ margin: "10px 0" }} />
          <strong>Clicked Token:</strong> "{tokenDetails.token}"<br />
          <div style={{ marginTop: "5px" }}>
            Score: <strong>{parseFloat(tokenDetails.score).toFixed(3)}</strong>
          </div>
        </div>
      )}
    </div>
  );
}

// Mount React app
const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);