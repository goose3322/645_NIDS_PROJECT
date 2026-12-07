
import { useMemo } from "react";
import { Card, Box, Typography } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import { Line } from "react-chartjs-2";

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler,
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Tooltip,
  Legend,
  Filler
);


export default function AlertTrendChart({ stats }) {
  const theme = useTheme();

  const chartData = useMemo(() => ({
    labels: stats?.labels ?? [],
    datasets: (stats?.datasets ?? []).map((dataset, index) => {
      const isHighSeverity = index === 1;

      const color = isHighSeverity
        ? theme.palette.error.main
        : theme.palette.primary.main;

      return {
        label: dataset.label,
        data: dataset.data,
        borderColor: color,
        backgroundColor: color,
        borderWidth: 2,
        pointRadius: 3,
        pointHoverRadius: 5,
        tension: 0.35,
        fill: false,
      };
    }),
  }), [stats, theme]);

  const options = useMemo(() => ({
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: "index",
      intersect: false,
    },
    plugins: {
      legend: {
        position: "bottom",
        labels: {
          color: theme.palette.text.secondary,
          usePointStyle: true,
          padding: 20,
        },
      },
      tooltip: {
        backgroundColor: theme.palette.background.paper,
        titleColor: theme.palette.text.primary,
        bodyColor: theme.palette.text.secondary,
        borderColor: theme.palette.divider,
        borderWidth: 1,
      },
    },
    scales: {
      x: {
        grid: {
          color: theme.palette.divider,
        },
        ticks: {
          color: theme.palette.text.secondary,
        },
      },
      y: {
        beginAtZero: true,
        grid: {
          color: theme.palette.divider,
        },
        ticks: {
          color: theme.palette.text.secondary,
          precision: 0,
        },
      },
    },
  }), [theme]);

  return (
    <Card sx={{ p: 2.5, minHeight: 390 }}>
      <Typography fontWeight={600}>
        Alert activity
      </Typography>

      <Typography variant="caption" color="text.secondary">
        Detection events over time
      </Typography>

      <Box sx={{ height: 300, mt: 2 }}>
        <Line data={chartData} options={options} />
      </Box>
    </Card>
  );
}
