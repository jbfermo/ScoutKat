import React, { useState, useEffect } from "react";
import ReactDOM from "react-dom/client";
import "./popup.css";
//import PredictionBox from "./components/predictionbox";
import RiskLevelBox from "./components/risklevelbox";
import TokensBox from "./components/tokensbox";
import Loading from "./components/loadingbox";
import RiskAndConfidence from "./components/riskandconfidence";
import Header from "./components/headerbox";
import InfoPage from "./info.jsx";
import Footer from "./components/footerbox";


// main app component for the popup, responsible for fetching data from the content script + managing diff components 
function App() {
  const [data, setData] = useState(null);
  const [tokenDetails, setTokenDetails] = useState(null);
  const [showInfo, setShowInfo] = useState(false);
  const [includeLLM, setIncludeLLM] = useState(false);

  useEffect(() => {
    // Load LLM preference from storage (safely)
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
      chrome.storage.local.get(["includeLLMExplanation"], (result) => {
        if (result.includeLLMExplanation !== undefined) {
          setIncludeLLM(result.includeLLMExplanation);
        }
      });
    }
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs?.[0]) {
        chrome.tabs.sendMessage(
          tabs[0].id,
          { type: "GET_LAST_RESULT" },
          (response) => {
            // Handle chrome.runtime.lastError
            if (chrome.runtime.lastError) {
              return;
            }
            if (response) {
              setData(response);
            }
          }
        );
      }
    });

    // listen for updates
    const handleMessage = (request) => {
      if (request.type === "RISK_UPDATE") {
        setData(request.data);
      }
      if (request.type === "TOKEN_CLICKED") {
        setTokenDetails(request.payload);
      }
    };

    chrome.runtime.onMessage.addListener(handleMessage);

    //remove listener when component unmounts
    return () => {
      chrome.runtime.onMessage.removeListener(handleMessage);
    };
  }, []);

  const handleLLMToggle = (checked) => {
    setIncludeLLM(checked);
    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.local) {
      chrome.storage.local.set({ includeLLMExplanation: checked });
    }
    // Notify content script of preference change
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs?.[0]) {
        chrome.tabs.sendMessage(
          tabs[0].id,
          { type: "LLM_PREFERENCE_CHANGED", includeLLM: checked }
        ).catch(() => {
          // error handling
        });
      }
    });
  };

  if (showInfo) {
    return (
      <div>
        <div className="info-header-wrapper">
          <Header title="About Me" onInfoClick={() => setShowInfo(false)} infoPage />
          <img src="./images/paw.png" alt="logo" className="info-header-logo" />
        </div>
        <InfoPage />
      </div>
    );
  }

  if (!data) {
    return (
      <Loading
        title ="Monitoring Text Fields"
        subtitle="(Type in a text field to see results)"
        onInfoClick={() => setShowInfo(true)}
      />
    );
  }

  return (
    <div>
      <Header
        title="ScoutKat"
        iconSrc="./images/paw_line.png"
        onInfoClick={() => setShowInfo(true)}
      />
      <RiskAndConfidence
        riskLevel={data.assessment_level}
        confidence={data.confidence}
      />
      <TokensBox tokens={data.important_tokens} />
      
      {/* LLM Explanation Toggle */}
      <div className="llm-explanation-container">
        <label className="llm-toggle-label">
          <input
            type="checkbox"
            checked={includeLLM}
            onChange={(e) => handleLLMToggle(e.target.checked)}
            className="llm-toggle-checkbox"
          />
          <span className="llm-toggle-text">AI Explanation</span>
        </label>
        {includeLLM && data.llm_interpretation && (
          <div className="llm-interpretation">
            <p className="llm-interpretation-text">{data.llm_interpretation}</p>
          </div>
        )}
      </div>
      
      <Footer />
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<App />);