
import {
  AppBar,
  Toolbar,
  Box,
  Typography,
  IconButton,
  Button,
} from "@mui/material";
import dayjs from 'dayjs';
import advancedFormat from 'dayjs/plugin/advancedFormat';

dayjs.extend(advancedFormat);

import NotificationsNoneOutlinedIcon from "@mui/icons-material/NotificationsNoneOutlined";
import HelpOutlineOutlinedIcon from "@mui/icons-material/HelpOutlineOutlined";
import FileDownloadOutlinedIcon from "@mui/icons-material/FileDownloadOutlined";

export default function Header() {
  const formattedDate = dayjs().format('dddd, MMMM Do, YYYY');
  return (
    <AppBar
      position="sticky"
      elevation={0}
      color="transparent"
      sx={{
        bgcolor: "background.default",
        borderBottom: 1,
        borderColor: "divider",
      }}
    >
      <Toolbar sx={{ minHeight: "88px !important", px: { xs: 2, md: 4 } }}>
        <Box sx={{ flexGrow: 1 }}>
          <Typography variant="h5">
            Security overview
          </Typography>

          <Typography variant="caption" color="text.secondary">
            Live network intelligence · {formattedDate}
          </Typography>
        </Box>

        <IconButton color="inherit" aria-label="Help">
          <HelpOutlineOutlinedIcon />
        </IconButton>

        <IconButton
          color="inherit"
          aria-label="Notifications"
          sx={{ mx: 1 }}
        >
          <NotificationsNoneOutlinedIcon />
        </IconButton>

        <Button
          variant="outlined"
          color="primary"
          startIcon={<FileDownloadOutlinedIcon />}
          sx={{ display: { xs: "none", sm: "inline-flex" } }}
        >
          Export report
        </Button>
      </Toolbar>
    </AppBar>
  );
}
