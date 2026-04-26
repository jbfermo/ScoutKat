import React from "react";

//  component displays the important tokens that contributed to the risk assessment + scores + image mascot
function TokensBox({ tokens }) {
  if (!tokens || !tokens.length) return null;

  return (
    <div className="relative-container">
      <div className="components-box">
        <strong>Important Tokens</strong>
        {tokens.map(([token, score], idx) => (
          <div key={idx}>
            "{token}" ({score.toFixed(3)})
          </div>
        ))}
      </div>
      <img
        src="./images/meerkat_muted.png"
        alt="Decorative"
        className="decorative-image"
      />
    </div>
  );
}

export default TokensBox;