
import { Box } from "@mui/material";
import { useEffect, useState } from "react";

import MetricCard from "./MetricCard";

import NotificationsActiveOutlinedIcon from "@mui/icons-material/NotificationsActiveOutlined";
import WarningAmberOutlinedIcon from "@mui/icons-material/WarningAmberOutlined";
import LanOutlinedIcon from "@mui/icons-material/LanOutlined";
import SpeedOutlinedIcon from "@mui/icons-material/SpeedOutlined";



export default function MetricCards() {
    
  const [metrics, setMetrics] = useState([
    {
      title: "Total packets",
      value: "0",
      subtitle: "Packets captured",
      icon: <LanOutlinedIcon />,
      color: "primary.main",
    },
    {
      title: "Total alerts",
      value: "0",
      subtitle: "Detections generated",
      icon: <NotificationsActiveOutlinedIcon />,
      color: "warning.main",
    },
    {
      title: "High severity",
      value: "0",
      subtitle: "High severity alerts",
      icon: <WarningAmberOutlinedIcon />,
      color: "error.main",
    },
    {
      title: "Interfaces",
      value: "0",
      subtitle: "Configured for monitoring",
      icon: <SpeedOutlinedIcon />,
      color: "success.main",
    },
  ]);

  useEffect(() => {
    async function loadMetrics() {
      try {
        const response = await fetch("http://localhost:5000/dashboard-stats");
        const data = await response.json();
        setMetrics((prevMetrics) => {
          const updatedMetrics = [...prevMetrics];
          updatedMetrics[0].value = data.total_packets;
          updatedMetrics[1].value = data.total_alerts;
          updatedMetrics[2].value = data.high_alerts;
          updatedMetrics[3].value = data.interfaces;
          return updatedMetrics;
        });
      } catch (error) {
        console.error("Error fetching metrics:", error);
      }
    }

    loadMetrics();
  }, []);

  return (
    <Box
      sx={{
        display: "grid",
        gridTemplateColumns: {
          xs: "1fr",
          sm: "repeat(2, 1fr)",
          xl: "repeat(4, 1fr)",
        },
        gap: 2,
      }}
    >
      {metrics.map((metric) => (
        <MetricCard key={metric.title} {...metric} />
      ))}
    </Box>
  );
}
