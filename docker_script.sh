#!/bin/bash

# Get the current date and time in the format YYYYMMDD_HHMMSS
TIMESTAMP=$(date "+%Y%m%d_%H%M%S")

# Set variables
IMAGE_NAME="captcha_${TIMESTAMP}"
TAG="latest"
TAR_FILE="${IMAGE_NAME}.tar"
REMOTE_USER="denisfeo"
REMOTE_IP="62.84.118.213"
REMOTE_PATH="docker-tar-files"

# Build the Docker image
echo "Building Docker image..."
docker build -t ${IMAGE_NAME}:${TAG} .

# Save the Docker image to a tar file
echo "Saving Docker image to tar file..."
docker save -o ${TAR_FILE} ${IMAGE_NAME}:${TAG}

# Transfer the tar file to the remote VM
echo "Transferring Docker image to remote VM..."
scp ${TAR_FILE} ${REMOTE_USER}@${REMOTE_IP}:${REMOTE_PATH}

# Remove the tar file locally
echo "Removing local tar file..."
rm ${TAR_FILE}

# Done
echo "Docker image transfer completed."
