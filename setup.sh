#!/usr/bin/env bash

set -e

# Ensure the example environment file exists
if [ ! -f .env.example ]; then
    echo "Error: .env.example not found."
    exit 1
fi

# Create .env only if it does not already exist
if [ ! -f .env ]; then
    cp .env.example .env
    echo ".env created from .env.example"
else
    echo ".env already exists. Keeping existing configuration."
fi

# Generate a secret key if the default placeholder is present
if grep -q '^SECRET_KEY=replace-this-with-a-secret-key$' .env; then
    SECRET=$(openssl rand -hex 32)

    sed -i "s|^SECRET_KEY=replace-this-with-a-secret-key$|SECRET_KEY=$SECRET|" .env

    echo "A new SECRET_KEY was generated."
fi

# Set restrictive permissions
chmod 600 .env

echo "Environment setup completed."