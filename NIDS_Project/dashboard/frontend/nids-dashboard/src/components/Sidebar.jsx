
import {
  Box,
  Typography,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Divider,
  Chip,
} from "@mui/material";

import { alpha } from "@mui/material/styles";

import DashboardOutlinedIcon from "@mui/icons-material/DashboardOutlined";
import WarningAmberOutlinedIcon from "@mui/icons-material/WarningAmberOutlined";
import MonitorHeartOutlinedIcon from "@mui/icons-material/MonitorHeartOutlined";
import BarChartOutlinedIcon from "@mui/icons-material/BarChartOutlined";
import TrackChangesOutlinedIcon from "@mui/icons-material/TrackChangesOutlined";
import PublicOutlinedIcon from "@mui/icons-material/PublicOutlined";
import TerminalOutlinedIcon from "@mui/icons-material/TerminalOutlined";
import SettingsOutlinedIcon from "@mui/icons-material/SettingsOutlined";
import ShieldOutlinedIcon from "@mui/icons-material/ShieldOutlined";
import CircleIcon from "@mui/icons-material/Circle";

const navigation = [
  {
    section: "MONITOR",
    items: [
      { label: "Overview", icon: <DashboardOutlinedIcon />, selected: true },
      { label: "Alerts", icon: <WarningAmberOutlinedIcon />, count: 24 },
      { label: "Packet events", icon: <MonitorHeartOutlinedIcon /> },
      { label: "Traffic analysis", icon: <BarChartOutlinedIcon /> },
    ],
  },
  {
    section: "INVESTIGATE",
    items: [
      { label: "Threat hunting", icon: <TrackChangesOutlinedIcon /> },
      { label: "Network map", icon: <PublicOutlinedIcon /> },
      { label: "Rules", icon: <TerminalOutlinedIcon /> },
    ],
  },
  {
    section: "SYSTEM",
    items: [
      { label: "Settings", icon: <SettingsOutlinedIcon /> },
    ],
  },
];

export default function Sidebar() {
  return (
    <Box
      component="aside"
      sx={(theme) => ({
        width: 240,
        height: "100vh",
        position: "fixed",
        left: 0,
        top: 0,
        display: { xs: "none", md: "flex" },
        flexDirection: "column",
        bgcolor: "background.default",
        borderRight: 1,
        borderColor: "divider",
        zIndex: theme.zIndex.drawer,
      })}
    >
      {/* Logo */}
      <Box
        sx={{
          height: 88,
          display: "flex",
          alignItems: "center",
          px: 3,
          gap: 1.5,
          borderBottom: 1,
          borderColor: "divider",
        }}
      >
        <ShieldOutlinedIcon color="primary" sx={{ fontSize: 30 }} />

        <Typography fontWeight={800} letterSpacing={2}>
          SENTINEL
        </Typography>

        <Typography
          variant="caption"
          color="primary.main"
          fontWeight={700}
          letterSpacing={1}
        >
          NIDS
        </Typography>
      </Box>

      {/* Navigation */}
      <Box sx={{ flexGrow: 1, overflowY: "auto", py: 2 }}>
        {navigation.map((group) => (
          <Box key={group.section} sx={{ mb: 2 }}>
            <Typography
              variant="caption"
              color="text.secondary"
              sx={{
                fontWeight: 700,
                letterSpacing: 2,
                px: 3,
                py: 1.5,
                display: "block",
              }}
            >
              {group.section}
            </Typography>

            <List disablePadding>
              {group.items.map((item) => (
                <ListItemButton
                  key={item.label}
                  selected={item.selected}
                  sx={(theme) => ({
                    mx: 1.5,
                    mb: 0.5,
                    minHeight: 46,

                    "&.Mui-selected": {
                      bgcolor: alpha(theme.palette.primary.main, 0.12),
                      borderLeft: 3,
                      borderColor: "primary.main",
                    },

                    "&.Mui-selected:hover": {
                      bgcolor: alpha(theme.palette.primary.main, 0.18),
                    },
                  })}
                >
                  <ListItemIcon
                    sx={{
                      minWidth: 34,
                      color: item.selected
                        ? "primary.main"
                        : "text.secondary",
                    }}
                  >
                    {item.icon}
                  </ListItemIcon>

                  <ListItemText
                    primary={item.label}
                    primaryTypographyProps={{
                      fontSize: 13,
                      fontWeight: item.selected ? 600 : 500,
                    }}
                  />

                  {item.count !== undefined && (
                    <Chip
                      label={item.count}
                      size="small"
                      color="error"
                      sx={{ height: 22, fontSize: 11 }}
                    />
                  )}
                </ListItemButton>
              ))}
            </List>
          </Box>
        ))}
      </Box>

      {/* Sensor status */}
      <Box
        sx={{
          mx: 1.5,
          mb: 2,
          p: 2,
          border: 1,
          borderColor: "divider",
          borderRadius: 2,
          bgcolor: "background.paper",
        }}
      >
        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <CircleIcon color="success" sx={{ fontSize: 10 }} />

          <Typography fontSize={13} fontWeight={600}>
            Sensor online
          </Typography>
        </Box>

        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: "block", mt: 1 }}
        >
          ens5 · ens6
        </Typography>

        <Typography variant="caption" color="text.secondary">
          Monitoring active
        </Typography>
      </Box>

      <Divider />

      {/* User profile */}
      <Box sx={{ p: 2, display: "flex", alignItems: "center", gap: 1.5 }}>
        <Box
          sx={{
            width: 36,
            height: 36,
            borderRadius: "50%",
            bgcolor: "action.selected",
            display: "grid",
            placeItems: "center",
            color: "primary.main",
            fontWeight: 700,
            fontSize: 12,
          }}
        >
          N
        </Box>

        <Box>
          <Typography fontSize={12} fontWeight={600}>
            NIDS Analyst
          </Typography>

          <Typography variant="caption" color="text.secondary">
            Security Monitor
          </Typography>
        </Box>
      </Box>
    </Box>
  );
}
