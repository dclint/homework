#!/usr/bin/env python3
"""
Web application for Homework 6
Logs access requests to PostgreSQL database and returns last 10 entries
"""

import os
import sys
from datetime import datetime
from flask import Flask, jsonify, request

try:
    import psycopg2
    from psycopg2 import pool
except ImportError:
    print("ERROR: psycopg2 not installed. Run: pip install psycopg2-binary")
    sys.exit(1)

app = Flask(__name__)

# Database configuration from environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'postgres'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'homework6'),
    'user': os.getenv('DB_USER', 'homework6_user'),
    'password': os.getenv('DB_PASSWORD', 'homework6_password')
}

# Connection pool for PostgreSQL
connection_pool = None


def get_connection_pool():
    """Create connection pool if not exists"""
    global connection_pool
    if connection_pool is None:
        try:
            connection_pool = psycopg2.pool.SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **DB_CONFIG
            )
        except Exception as e:
            app.logger.error(f"Failed to create connection pool: {e}")
            raise
    return connection_pool


def ensure_database_schema():
    """Ensure the access_logs table exists"""
    pool = get_connection_pool()
    if pool:
        try:
            conn = pool.getconn()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS access_logs (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMP NOT NULL,
                    client_ip VARCHAR(45) NOT NULL
                );
            """)
            conn.commit()
            cursor.close()
            pool.putconn(conn)
        except Exception as e:
            app.logger.error(f"Failed to create schema: {e}")


@app.route('/', methods=['GET'])
def index():
    """Main endpoint that logs the request and returns last 10 entries"""
    try:
        # Get client IP address
        client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        if client_ip:
            # Handle case when there are multiple IPs
            client_ip = client_ip.split(',')[0].strip()
        
        # Log the access
        pool = get_connection_pool()
        conn = pool.getconn()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO access_logs (timestamp, client_ip) VALUES (%s, %s)",
            (datetime.now(), client_ip)
        )
        conn.commit()
        
        # Get last 10 entries
        cursor.execute(
            "SELECT timestamp, client_ip FROM access_logs ORDER BY id DESC LIMIT 10"
        )
        rows = cursor.fetchall()
        
        cursor.close()
        pool.putconn(conn)
        
        # Format response
        entries = [
            {
                'timestamp': str(row[0]),
                'client_ip': row[1]
            }
            for row in rows
        ]
        
        # Return as JSON
        return jsonify({
            'status': 'success',
            'current_request': {
                'timestamp': datetime.now().isoformat(),
                'client_ip': client_ip
            },
            'last_10_entries': entries
        }), 200
        
    except Exception as e:
        app.logger.error(f"Error processing request: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        pool = get_connection_pool()
        if pool:
            conn = pool.getconn()
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            pool.putconn(conn)
            return jsonify({'status': 'healthy'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 503


if __name__ == '__main__':
    # Ensure database schema exists
    ensure_database_schema()
    
    # Get port from environment or default to 80
    port = int(os.getenv('PORT', '80'))
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=port, debug=False)

