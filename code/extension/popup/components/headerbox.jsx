import React from "react";
import { Typography, Box, useTheme } from "@mui/material";

const Header = ({ title, iconSrc, onInfoClick, infoPage }) => {
  const theme = useTheme();

  return (
    <Box
      className="header-box"
      sx={{
        display: "flex",
        alignItems: "center",
        gap: 2,
      }}
    >
      <Typography
        fontSize="25px"
        fontWeight="bold"
        color={theme.palette.common.white}
      >
        {title}
      </Typography>

      {iconSrc && (
        <img
          src={iconSrc}
          alt="icon"
          style={{ width: "170px", height: "20px" }}
        />
      )}

      {onInfoClick && (
        <Box sx={{ display: "flex", alignItems: "center" }}>
          <span
            onClick={onInfoClick}
            style={{
              color: theme.palette.common.white,
              cursor: "pointer",
              width: "15px",
              height: "15px",
              borderRadius: "50%",
              border: "1px solid white",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: infoPage ? "14px" : "12px",
              fontWeight: "bold",
              marginLeft: "-8px",
              padding: infoPage ? "2px 3px" : "0",
            }}
          >
            {infoPage ? "←" : "i"}
          </span>
        </Box>
      )}
    </Box>
  );
};

export default Header;