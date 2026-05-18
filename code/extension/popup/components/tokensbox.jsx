import React from "react";

//  component displays the important tokens that contributed to the risk assessment + scores + direction labels
function TokensBox({ tokens }) {
  if (!tokens || !tokens.length) return null;

  return (
    <div className="relative-container">
      <div className="components-box">
        <strong>Important Tokens</strong>
        {tokens.map((tokenItem, idx) => {
          // Handle both old format [token, score] and new format {token, score, direction}
          const token = typeof tokenItem === 'object' && 'token' in tokenItem ? tokenItem.token : tokenItem[0];
          const score = typeof tokenItem === 'object' && 'score' in tokenItem ? tokenItem.score : tokenItem[1];
          const direction = typeof tokenItem === 'object' && 'direction' in tokenItem ? tokenItem.direction : null;
          
          return (
            <div key={idx} className="token-item">
              "{token}" ({typeof score === 'number' ? score.toFixed(3) : score})
              {direction && <span className={`direction-badge direction-${direction}`}>{direction}</span>}
            </div>
          );
        })}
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