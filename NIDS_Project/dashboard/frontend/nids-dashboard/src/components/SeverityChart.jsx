
import { useMemo } from "react";
import { Card, Box, Typography } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import { Doughnut } from "react-chartjs-2";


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


export default function SeverityChart({ stats }) {
  const theme = useTheme();

  const chartData = useMemo(() => ({
    labels: stats?.labels ?? [],
    datasets: [
      {
        data: stats?.data ?? [],
        backgroundColor: [
          theme.palette.error.main,
          theme.palette.warning.main,
        ],
        borderColor: theme.palette.background.paper,
        borderWidth: 3,
        hoverOffset: 6,
      },
    ],
  }), [stats, theme]);

  const centerTextPlugin = useMemo(() => ({
    id: "centerText",

    afterDraw(chart) {
      const { ctx, chartArea } = chart;

      if (!chartArea) return;

      const centerX = (chartArea.left + chartArea.right) / 2;
      const centerY = (chartArea.top + chartArea.bottom) / 2;

      ctx.save();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";

      ctx.font = "bold 26px Arial";
      ctx.fillStyle = theme.palette.text.primary;
      ctx.fillText(stats?.total ?? 0, centerX, centerY - 8);

      ctx.font = "12px Arial";
      ctx.fillStyle = theme.palette.text.secondary;
      ctx.fillText("Total alerts", centerX, centerY + 17);

      ctx.restore();
    },
  }), [stats, theme]);

  const options = useMemo(() => ({
    responsive: true,
    maintainAspectRatio: false,
    cutout: "72%",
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
  }), [theme]);

  return (
    <Card sx={{ p: 2.5, minHeight: 390 }}>
      <Typography fontWeight={600}>
        Severity distribution
      </Typography>

      <Typography variant="caption" color="text.secondary">
        Alert breakdown by severity
      </Typography>

      <Box
        sx={{
          height: 300,
          mt: 2,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <Doughnut
          data={chartData}
          options={options}
          plugins={[centerTextPlugin]}
        />
      </Box>
    </Card>
  );
}
