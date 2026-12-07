
import { useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import { getAlerts } from "../services/api";

function SeverityChip({ severity }) {
  const color =
    severity === "High"
      ? "error"
      : severity === "Medium"
        ? "warning"
        : "success";

  return (
    <Chip
      label={severity || "Unknown"}
      color={color}
      size="small"
      variant="outlined"
    />
  );
}

function formatTimestamp(timestamp) {
  if (!timestamp) return "—";

  const date = new Date(timestamp);

  if (Number.isNaN(date.getTime())) return timestamp;

  return date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export default function LiveAlertStream() {
  const [alerts, setAlerts] = useState([]);
  const [severity, setSeverity] = useState("");
  const [search, setSearch] = useState("");
  const [paused, setPaused] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadAlerts() {
      try {
        const result = await getAlerts({ severity, limit: 50 });

        if (active) {
          setAlerts(result.alerts);
          setError("");
        }
      } catch (err) {
        console.error("Failed to load alerts:", err);

        if (active) {
          setError("Unable to retrieve alerts from the NIDS API.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadAlerts();

    if (paused) {
      return () => {
        active = false;
      };
    }

    const interval = setInterval(loadAlerts, 3000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [severity, paused]);

  const filteredAlerts = useMemo(() => {
    const searchTerm = search.toLowerCase();

    return alerts.filter((alert) =>
      [
        alert.rule,
        alert.source_ip,
        alert.destination_ip,
        alert.message,
      ]
        .filter(Boolean)
        .some((value) => value.toLowerCase().includes(searchTerm))
    );
  }, [alerts, search]);

  return (
    <Card>
      <CardContent>
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 2,
            mb: 2,
          }}
        >
          <Box>
            <Typography variant="h6" fontWeight={600}>
              Live alert stream
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Most recent detection events
            </Typography>
          </Box>

          <Box sx={{ display: "flex", gap: 1, alignItems: "center" }}>
            <Chip
              label={paused ? "Paused" : "Live"}
              color={paused ? "default" : "success"}
              size="small"
              variant="outlined"
            />

            <Button
              size="small"
              variant="outlined"
              onClick={() => setPaused((current) => !current)}
            >
              {paused ? "Resume" : "Pause"}
            </Button>
          </Box>
        </Box>

        <Box
          sx={{
            display: "flex",
            gap: 2,
            mb: 2,
            flexWrap: "wrap",
          }}
        >
          <TextField
            size="small"
            placeholder="Search alerts..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            sx={{ flex: 1, minWidth: 200 }}
          />

          <FormControl size="small" sx={{ minWidth: 150 }}>
            <InputLabel>Severity</InputLabel>
            <Select
              value={severity}
              label="Severity"
              onChange={(event) => setSeverity(event.target.value)}
            >
              <MenuItem value="">All severities</MenuItem>
              <MenuItem value="High">High</MenuItem>
              <MenuItem value="Medium">Medium</MenuItem>
              <MenuItem value="Low">Low</MenuItem>
            </Select>
          </FormControl>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 5 }}>
            <CircularProgress size={28} />
          </Box>
        ) : (
          <TableContainer sx={{ maxHeight: 420 }}>
            <Table stickyHeader size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Time</TableCell>
                  <TableCell>Severity</TableCell>
                  <TableCell>Detection rule</TableCell>
                  <TableCell>Source IP</TableCell>
                  <TableCell>Destination IP</TableCell>
                  <TableCell>Events</TableCell>
                  <TableCell>Message</TableCell>
                </TableRow>
              </TableHead>

              <TableBody>
                {filteredAlerts.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={7} align="center">
                      <Typography
                        variant="body2"
                        color="text.secondary"
                        sx={{ py: 3 }}
                      >
                        No alerts found
                      </Typography>
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredAlerts.map((alert) => (
                    <TableRow
                      key={alert.id}
                      hover
                    >
                      <TableCell sx={{ whiteSpace: "nowrap" }}>
                        {formatTimestamp(alert.timestamp)}
                      </TableCell>

                      <TableCell>
                        <SeverityChip severity={alert.severity} />
                      </TableCell>

                      <TableCell sx={{ whiteSpace: "nowrap" }}>
                        {alert.rule}
                      </TableCell>

                      <TableCell sx={{ fontFamily: "monospace" }}>
                        {alert.source_ip || "—"}
                      </TableCell>

                      <TableCell sx={{ fontFamily: "monospace" }}>
                        {alert.destination_ip || "—"}
                      </TableCell>

                      <TableCell>
                        {alert.event_count ?? "—"}
                      </TableCell>

                      <TableCell sx={{ minWidth: 220 }}>
                        {alert.message || "—"}
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </TableContainer>
        )}

        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: "block", mt: 1.5 }}
        >
          Showing {filteredAlerts.length} of {alerts.length} retrieved alerts
        </Typography>
      </CardContent>
    </Card>
  );
}
