# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

"""
Custom Security Manager for Hybrid Authentication
Enables both OAuth and form-based (AUTH_DB) login simultaneously
"""

import logging
from flask import current_app
from superset.security import SupersetSecurityManager

logger = logging.getLogger(__name__)


class CustomSecurityManager(SupersetSecurityManager):
    """
    Custom security manager that supports hybrid authentication.

    Allows both:
    - OAuth authentication (Google, etc.)
    - Form-based authentication (email/password)

    Registers a custom blueprint to handle form-based login alongside OAuth.
    """

    def register_views(self):
        """
        Register views including form-based login for hybrid auth.
        """
        # Call parent's register_views to register OAuth routes
        super().register_views()

        # Register the hybrid authentication blueprint for form-based login
        try:
            from hybrid_auth_blueprint import register_hybrid_auth_blueprint

            register_hybrid_auth_blueprint(current_app)
            logger.info(
                "Hybrid authentication: OAuth + form-based login routes enabled"
            )
        except Exception as e:
            logger.warning(f"Could not register hybrid auth blueprint: {e}")
