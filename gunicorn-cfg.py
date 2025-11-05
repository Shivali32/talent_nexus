# -*- encoding: utf-8 -*-
"""
Gunicorn Configuration for Render.com
"""
import os

# Render.com sets PORT environment variable automatically
port = os.environ.get('PORT', '5005')
bind = f'0.0.0.0:{port}'
workers = 2
worker_class = 'sync'
timeout = 120
keepalive = 5
accesslog = '-'
errorlog = '-'
loglevel = 'info'
capture_output = True
enable_stdio_inheritance = True
