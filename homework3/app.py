#!/usr/bin/env python3
"""
Simple web service that displays name and application version
"""

from flask import Flask, render_template_string
import os

app = Flask(__name__)

# Application configuration
APP_NAME = "Homework3 Web Service"
APP_VERSION = os.environ.get("APP_VERSION", "2.0.1")
DEVELOPER_NAME = "Dmitry Bezyaev"

@app.route('/')
def home():
    """Main page displaying name and version"""
    html_template = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{{ app_name }}</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                margin: 0;
                padding: 0;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                color: white;
            }
            .container {
                text-align: center;
                background: rgba(255, 255, 255, 0.1);
                padding: 40px;
                border-radius: 20px;
                backdrop-filter: blur(10px);
                box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
                border: 1px solid rgba(255, 255, 255, 0.18);
            }
            h1 {
                font-size: 2.5em;
                margin-bottom: 20px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            .info {
                font-size: 1.2em;
                margin: 10px 0;
                padding: 10px;
                background: rgba(255, 255, 255, 0.2);
                border-radius: 10px;
            }
            .version {
                font-weight: bold;
                color: #ffd700;
            }
            .name {
                font-weight: bold;
                color: #87ceeb;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>{{ app_name }}</h1>
            <div class="info">
                <span class="name">Разработчик:</span> {{ developer_name }}
            </div>
            <div class="info">
                <span class="version">Версия приложения:</span> {{ app_version }}
            </div>
            <div class="info">
                <span>Статус:</span> Сервис работает корректно ✅
            </div>
        </div>
    </body>
    </html>
    """
    
    return render_template_string(
        html_template,
        app_name=APP_NAME,
        developer_name=DEVELOPER_NAME,
        app_version=APP_VERSION
    )

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "developer": DEVELOPER_NAME
    }

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
