
#!/bin/bash

# Initialize the NIDS project and install necessary packages

# Determine project root
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Add local bin directory to PATH if not already configured
if ! grep -qF 'export PATH="$HOME/.local/bin:$PATH"' ~/.bashrc; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
fi

export PATH="$HOME/.local/bin:$PATH"

# Update package repositories
sudo apt update

# Install system dependencies
sudo apt install -y \
    tcpdump \
    libpcap-dev \
    python3-scapy \
    nodejs \
    npm

# Display installed Node.js and npm versions
echo "Node.js version:"
node --version

echo "npm version:"
npm --version

# Initialize SQLite database
echo "Initializing NIDS database..."
cd "$PROJECT_DIR"
python3 -m database.database

# Install frontend dependencies
echo "Installing React frontend dependencies..."
cd "$PROJECT_DIR/dashboard/frontend/nids-dashboard"
npm install

echo "Project initialization complete!"
