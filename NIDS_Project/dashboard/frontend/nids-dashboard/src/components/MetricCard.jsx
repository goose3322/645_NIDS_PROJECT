
import { Card, Box, Typography } from "@mui/material";

export default function MetricCard({
  title,
  value,
  subtitle,
  icon,
  color = "primary.main",
}) {
  return (
    <Card
      sx={{
        p: 2,
        minHeight: 138,
        position: "relative",
        overflow: "hidden",
      }}
    >
      <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 1.5 }}>
        <Box sx={{ color, display: "flex" }}>
          {icon}
        </Box>

        <Typography
          variant="caption"
          color="text.secondary"
          fontWeight={700}
          letterSpacing={1}
        >
          {title.toUpperCase()}
        </Typography>
      </Box>

      <Typography variant="h4">
        {value}
      </Typography>

      <Typography
        variant="caption"
        color="text.secondary"
        sx={{ display: "block", mt: 1 }}
      >
        {subtitle}
      </Typography>
    </Card>
  );
}
