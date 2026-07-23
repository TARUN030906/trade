#!/bin/bash
# AlphaForge AI monorepo dev setup script
echo "Configuring AlphaForge AI Dev environment..."

# Copy environment variables
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

# Install dependencies if npm is available
if command -v npm &> /dev/null; then
  echo "Installing root npm workspace dependencies..."
  npm install
else
  echo "npm not found. Skipping workspaces npm install."
fi

echo "Done setting up dev environment."
