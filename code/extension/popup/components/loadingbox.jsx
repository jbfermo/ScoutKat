import React, { useEffect } from "react";
import { Typography, Box, useTheme } from "@mui/material";
import Header from "./headerbox";
import "../popup.css";

const Loading = ({ title, subtitle, onInfoClick }) => {
  useEffect(() => {
    // adds the class to the body when the component mounts
    document.body.classList.add("loading-active");

    // removes the class when the component unmounts
    return () => {
      document.body.classList.remove("loading-active");
    };
  }, []);

  return (

      <div className="loading-box">
        <Header
          title="ScoutKat"
          iconSrc="./images/paw_line.png"
          onInfoClick={onInfoClick}
        />

        <div className="monitoring-box">
          <Typography fontSize="22px" fontWeight="bold" color="#ffffff" sx={{ marginBottom: "8px" }}>
            {title}
          </Typography>
          <Typography fontSize="14px" color="#ffffff">
            {subtitle}
          </Typography>
          <img
            src="./images/meerkat_muted_cropped.png"
          />
        </div>
      </div>
  );
};

export default Loading;
