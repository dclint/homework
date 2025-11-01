#!/bin/bash
# Backup script for Homework 6 PostgreSQL database

# Configuration
BACKUP_DIR="/backups"
REMOTE_BACKUP_DIR="${HOME}/homework6_backups"
CONTROL_HOST="${CONTROL_HOST:-}"
CONTROL_USER="${CONTROL_USER:-ubuntu}"
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
BACKUP_FILE="${BACKUP_DIR}/backup_${TIMESTAMP}.sql"

# Database configuration
DB_HOST="postgres"
DB_PORT="5432"
DB_NAME="homework6"
DB_USER="homework6_user"
DB_PASSWORD="homework6_password"

# Create backup directory if it doesn't exist
mkdir -p "${BACKUP_DIR}"

# Find running PostgreSQL container
POSTGRES_CONTAINER=$(docker ps --filter "name=postgres" --format "{{.ID}}" | head -n1)

if [ -z "${POSTGRES_CONTAINER}" ]; then
    echo "ERROR: PostgreSQL container not found"
    exit 1
fi

# Perform database dump
docker exec "${POSTGRES_CONTAINER}" \
    pg_dump -U "${DB_USER}" -d "${DB_NAME}" \
    --no-owner --no-acl \
    > "${BACKUP_FILE}"

# Check if dump was successful
if [ $? -eq 0 ]; then
    echo "Backup created successfully: ${BACKUP_FILE}"
    
    # Compress the backup
    gzip "${BACKUP_FILE}"
    
    BACKUP_FILE_GZ="${BACKUP_FILE}.gz"
    
    # Copy to control host if specified
    if [ -n "${CONTROL_HOST}" ]; then
        echo "Copying backup to control host ${CONTROL_HOST}..."
        rsync -avz -e "ssh -o StrictHostKeyChecking=no" \
            "${BACKUP_FILE_GZ}" \
            "${CONTROL_USER}@${CONTROL_HOST}:${REMOTE_BACKUP_DIR}/" 2>&1
        
        if [ $? -eq 0 ]; then
            echo "Backup copied successfully to control host"
        else
            echo "Warning: Failed to copy backup to control host"
        fi
    fi
    
    # Delete backups older than 7 days (local)
    find "${BACKUP_DIR}" -name "backup_*.sql.gz" -mtime +7 -delete
    
    # Delete backups older than 7 days (remote) if control host is set
    if [ -n "${CONTROL_HOST}" ]; then
        ssh -o StrictHostKeyChecking=no "${CONTROL_USER}@${CONTROL_HOST}" \
            "find ${REMOTE_BACKUP_DIR} -name 'backup_*.sql.gz' -mtime +7 -delete" 2>/dev/null
    fi
    
    exit 0
else
    echo "ERROR: Backup failed"
    rm -f "${BACKUP_FILE}"
    exit 1
fi

