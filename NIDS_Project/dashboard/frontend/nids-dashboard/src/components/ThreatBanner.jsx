
import { Alert, Box, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";

import WarningAmberOutlinedIcon from "@mui/icons-material/WarningAmberOutlined";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";

export default function ThreatBanner() {
  return (
    <Alert
      severity="error"
      icon={<WarningAmberOutlinedIcon />}
      sx={(theme) => ({
        bgcolor: alpha(theme.palette.error.main, 0.06),
        border: 1,
        borderColor: alpha(theme.palette.error.main, 0.35),
        color: "text.primary",

        "& .MuiAlert-icon": {
          color: "error.main",
        },
      })}
      action={
        <Box sx={{ display: "flex", alignItems: "center", color: "error.main" }}>
          <Typography variant="caption" fontWeight={700}>
            Review alerts
          </Typography>

          <ChevronRightIcon fontSize="small" />
        </Box>
      }
    >
      <Typography fontWeight={700} fontSize={13}>
        Network monitoring active
      </Typography>

      <Typography variant="caption" color="text.secondary">
        Your NIDS is monitoring configured network interfaces for suspicious activity.
      </Typography>
    </Alert>
  );
}
