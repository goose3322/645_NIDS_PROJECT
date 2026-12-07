
import { createTheme } from "@mui/material/styles";

const theme = createTheme({
  palette: {
    mode: "dark",

    background: {
      default: "#080F17",
      paper: "#0D1721",
    },

    primary: {
      main: "#62B9E9",
      light: "#91D2F4",
      dark: "#328CBF",
    },

    error: {
      main: "#E85E75",
    },

    warning: {
      main: "#E9A94F",
    },

    success: {
      main: "#55C6A5",
    },

    text: {
      primary: "#E5EDF5",
      secondary: "#8494A4",
    },

    divider: "#1E2B38",

    // Additional dashboard colors
    chart: {
      blue: "#62B9E9",
      red: "#E85E75",
      yellow: "#E9A94F",
      green: "#55C6A5",
    },
  },

  typography: {
    fontFamily: [
      "Inter",
      "Roboto",
      "Arial",
      "sans-serif",
    ].join(","),

    h5: {
      fontWeight: 600,
    },

    h4: {
      fontWeight: 700,
    },

    body2: {
      fontSize: "0.875rem",
    },

    caption: {
      fontSize: "0.7rem",
    },
  },

  shape: {
    borderRadius: 9,
  },

  spacing: 8,

  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
          border: "1px solid #1E2B38",
          boxShadow: "none",
        },
      },
    },

    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
      },
    },

    MuiButton: {
      styleOverrides: {
        root: {
          textTransform: "none",
          fontWeight: 600,
        },
      },
    },

    MuiListItemButton: {
      styleOverrides: {
        root: {
          borderRadius: 9,
        },
      },
    },
  },
});

export default theme;
