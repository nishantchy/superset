# Licensed to the Apache Software Foundation (ASF) under one or more
# contributor license agreements.  See the NOTICE file distributed with
# this work for additional information regarding copyright ownership.
# The ASF licenses this file to you under the Apache License, Version 2.0
# (the "License"); you may not use this file except in compliance with
# the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
#
# This file is used to override default Superset configuration in Docker
# It supports both public registration (email-based) and OAuth authentication

import os
import logging

logger = logging.getLogger()

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================
# Secure SECRET_KEY for development - change for production
SECRET_KEY = os.getenv("SECRET_KEY", "superset-oauth-dev-secret-key-change-in-production-2024")

# ============================================================================
# HYBRID AUTHENTICATION - OAUTH + FORM-BASED LOGIN
# ============================================================================

# Use AUTH_DB to enable form-based login
from flask_appbuilder.security.manager import AUTH_DB

# AUTH_DB enables form-based login routes. OAuth providers are added via OAUTH_PROVIDERS config.
AUTH_TYPE = AUTH_DB
logger.info("Database authentication enabled - will support OAuth providers via OAUTH_PROVIDERS config")

# ENABLE_AUTH_DB is not needed with AUTH_DB, but kept for compatibility
ENABLE_AUTH_DB = True
logger.info("Database authentication enabled alongside OAuth")

# Use custom security manager to support hybrid authentication
from superset_custom_security import CustomSecurityManager
CUSTOM_SECURITY_MANAGER = CustomSecurityManager

# ============================================================================
# OAUTH CONFIGURATION - GOOGLE LOGIN
# ============================================================================

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

# Configure OAuth providers (Google login)
if (
    GOOGLE_CLIENT_ID
    and GOOGLE_CLIENT_SECRET
    and GOOGLE_CLIENT_SECRET != "your_client_secret_here"
):
    OAUTH_PROVIDERS = [
        {
            "name": "google",
            "icon": "fa-google",
            "token_key": "access_token",
            "remote_app": {
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "api_base_url": "https://www.googleapis.com/oauth2/v2/",
                "client_kwargs": {"scope": "email profile"},
                "request_token_url": None,
                "access_token_url": "https://accounts.google.com/o/oauth2/token",
                "authorize_url": "https://accounts.google.com/o/oauth2/auth",
            },
        }
    ]
    logger.info(
        "Google OAuth provider configured - users can login with Google OR email"
    )
else:
    logger.info(
        "Google OAuth credentials not configured. "
        "Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env to enable Google login"
    )
    OAUTH_PROVIDERS = []

# ============================================================================
# USER REGISTRATION CONFIGURATION
# ============================================================================

# Enable public registration for both email and OAuth
# Users can register via email OR via Google OAuth
AUTH_USER_REGISTRATION = True
AUTH_USER_REGISTRATION_ROLE = "Gamma"  # Gamma role allows viewing dashboards/charts

# ============================================================================
# RECAPTCHA CONFIGURATION
# ============================================================================

RECAPTCHA_PUBLIC_KEY = os.environ.get("RECAPTCHA_PUBLIC_KEY") or None
RECAPTCHA_PRIVATE_KEY = os.environ.get("RECAPTCHA_PRIVATE_KEY") or None

# ============================================================================
# MAIL CONFIGURATION FOR EMAIL-BASED REGISTRATION
# ============================================================================

# Flask-Mail configuration for sending registration activation emails
MAIL_SERVER = os.environ.get("MAIL_SERVER", "localhost")
MAIL_PORT = int(os.environ.get("MAIL_PORT", "25"))
MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "false").lower() == "true"
MAIL_USE_SSL = os.environ.get("MAIL_USE_SSL", "false").lower() == "true"
MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "superset@superset.com")

# Flask-AppBuilder mail configuration (required for email functionality)
SMTP_HOST = os.environ.get("MAIL_SERVER", "localhost")
SMTP_STARTTLS = os.environ.get("MAIL_USE_TLS", "false").lower() == "true"
SMTP_SSL = os.environ.get("MAIL_USE_SSL", "false").lower() == "true"
SMTP_USER = os.environ.get("MAIL_USERNAME", "superset")
SMTP_PORT = int(os.environ.get("MAIL_PORT", "25"))
SMTP_PASSWORD = os.environ.get("MAIL_PASSWORD", "superset")
SMTP_MAIL_FROM = os.environ.get("MAIL_DEFAULT_SENDER", "superset@superset.com")

logger.info("Docker Superset configuration loaded successfully - Hybrid authentication enabled")
