
import { useEffect, useState } from "react";
import { Box, Alert, CircularProgress } from "@mui/material";

import Sidebar from "./Sidebar";
import Header from "./Header";
import ThreatBanner from "./ThreatBanner";
import MetricCards from "./MetricCards";
import AlertTrendChart from "./AlertTrendChart";
import SeverityChart from "./SeverityChart";
import LiveAlertStream from "./LiveAlertStream";

import {
  getTrafficStats,
  getAlertStats,
} from "../services/api";

export default function AppShell() {
  const [trafficStats, setTrafficStats] = useState(null);
  const [alertStats, setAlertStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const [traffic, alerts] = await Promise.all([
          getTrafficStats(),
          getAlertStats(),
        ]);

        setTrafficStats(traffic);
        setAlertStats(alerts);
      } catch (err) {
        console.error("Dashboard data request failed:", err);
        setError("Unable to retrieve dashboard statistics.");
      } finally {
        setLoading(false);
      }
    }

    loadDashboard();
  }, []);

  return (
    <Box
      sx={{
        display: "flex",
        minHeight: "100vh",
        bgcolor: "background.default",
      }}
    >
      <Sidebar />

      <Box
        component="main"
        sx={{
          flexGrow: 1,
          minWidth: 0,
          ml: { xs: 0, md: "240px" },
        }}
      >
        <Header />

        <Box
          sx={{
            p: { xs: 2, md: 3 },
            display: "flex",
            flexDirection: "column",
            gap: 2.5,
          }}
        >
          <ThreatBanner />

          <MetricCards />

          {error && <Alert severity="error">{error}</Alert>}

          {loading ? (
            <Box sx={{ display: "flex", justifyContent: "center", p: 8 }}>
              <CircularProgress />
            </Box>
          ) : (
            <Box
              sx={{
                display: "grid",
                gridTemplateColumns: {
                  xs: "1fr",
                  xl: "2fr 1fr",
                },
                gap: 2,
              }}
            >
              <AlertTrendChart stats={trafficStats} />
              <SeverityChart stats={alertStats} />
            </Box>
          )}

          <LiveAlertStream />
        </Box>
      </Box>
    </Box>
  );
}
