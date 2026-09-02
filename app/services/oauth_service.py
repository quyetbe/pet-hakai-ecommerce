"""
Real Google and Facebook OAuth 2.0 Authentication Service.
Handles authorization redirect URLs, token exchange, and user profile retrieval.
"""

import os
import logging
import urllib.parse
import requests
from typing import Dict, Any, Optional, Tuple
from flask import current_app

logger = logging.getLogger(__name__)


class OAuthService:
    """Service layer for Real Google and Facebook OAuth 2.0 authentication."""

    # Google OAuth Endpoints
    GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
    GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"

    # Facebook OAuth Endpoints
    FACEBOOK_AUTH_URL = "https://www.facebook.com/v18.0/dialog/oauth"
    FACEBOOK_TOKEN_URL = "https://graph.facebook.com/v18.0/oauth/access_token"
    FACEBOOK_USERINFO_URL = "https://graph.facebook.com/me"

    @classmethod
    def is_configured(cls, provider: str) -> bool:
        """Checks if real API credentials are configured for the provider."""
        provider = provider.lower()
        if provider == "google":
            client_id = current_app.config.get("GOOGLE_CLIENT_ID", "") or os.getenv("GOOGLE_CLIENT_ID", "")
            client_secret = current_app.config.get("GOOGLE_CLIENT_SECRET", "") or os.getenv("GOOGLE_CLIENT_SECRET", "")
            return bool(client_id.strip() and client_secret.strip())
        elif provider == "facebook":
            app_id = current_app.config.get("FACEBOOK_APP_ID", "") or os.getenv("FACEBOOK_APP_ID", "")
            app_secret = current_app.config.get("FACEBOOK_APP_SECRET", "") or os.getenv("FACEBOOK_APP_SECRET", "")
            return bool(app_id.strip() and app_secret.strip())
        return False

    @classmethod
    def get_google_auth_url(cls, redirect_uri: str, state: str = "") -> str:
        """Generates Google OAuth 2.0 consent URL."""
        client_id = current_app.config.get("GOOGLE_CLIENT_ID", "") or os.getenv("GOOGLE_CLIENT_ID", "")
        params = {
            "client_id": client_id.strip(),
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "select_account",
            "state": state,
        }
        return f"{cls.GOOGLE_AUTH_URL}?{urllib.parse.urlencode(params)}"

    @classmethod
    def exchange_google_code(cls, code: str, redirect_uri: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """
        Exchanges Google authorization code for access token and retrieves user info.
        """
        client_id = current_app.config.get("GOOGLE_CLIENT_ID", "") or os.getenv("GOOGLE_CLIENT_ID", "")
        client_secret = current_app.config.get("GOOGLE_CLIENT_SECRET", "") or os.getenv("GOOGLE_CLIENT_SECRET", "")

        try:
            token_resp = requests.post(
                cls.GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": client_id.strip(),
                    "client_secret": client_secret.strip(),
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                },
                timeout=10,
            )

            if token_resp.status_code != 200:
                logger.error("Google token exchange failed: %s", token_resp.text)
                return None, "Xác thực mã đăng nhập Google không thành công."

            token_data = token_resp.json()
            access_token = token_data.get("access_token")

            userinfo_resp = requests.get(
                cls.GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=10,
            )

            if userinfo_resp.status_code != 200:
                logger.error("Google userinfo fetch failed: %s", userinfo_resp.text)
                return None, "Không thể lấy thông tin tài khoản Google."

            userinfo = userinfo_resp.json()
            return {
                "id": userinfo.get("id"),
                "email": userinfo.get("email"),
                "name": userinfo.get("name") or userinfo.get("email", "").split("@")[0],
                "picture": userinfo.get("picture"),
            }, None

        except requests.RequestException as e:
            logger.error("Network error during Google OAuth: %s", str(e))
            return None, "Lỗi kết nối tới máy chủ Google."

    @classmethod
    def get_facebook_auth_url(cls, redirect_uri: str, state: str = "") -> str:
        """Generates Facebook OAuth 2.0 dialog URL."""
        app_id = current_app.config.get("FACEBOOK_APP_ID", "") or os.getenv("FACEBOOK_APP_ID", "")
        params = {
            "client_id": app_id.strip(),
            "redirect_uri": redirect_uri,
            "scope": "email,public_profile",
            "state": state,
        }
        return f"{cls.FACEBOOK_AUTH_URL}?{urllib.parse.urlencode(params)}"

    @classmethod
    def exchange_facebook_code(cls, code: str, redirect_uri: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """
        Exchanges Facebook authorization code for access token and retrieves user info.
        """
        app_id = current_app.config.get("FACEBOOK_APP_ID", "") or os.getenv("FACEBOOK_APP_ID", "")
        app_secret = current_app.config.get("FACEBOOK_APP_SECRET", "") or os.getenv("FACEBOOK_APP_SECRET", "")

        try:
            token_resp = requests.get(
                cls.FACEBOOK_TOKEN_URL,
                params={
                    "client_id": app_id.strip(),
                    "client_secret": app_secret.strip(),
                    "redirect_uri": redirect_uri,
                    "code": code,
                },
                timeout=10,
            )

            if token_resp.status_code != 200:
                logger.error("Facebook token exchange failed: %s", token_resp.text)
                return None, "Xác thực mã đăng nhập Facebook không thành công."

            token_data = token_resp.json()
            access_token = token_data.get("access_token")

            userinfo_resp = requests.get(
                cls.FACEBOOK_USERINFO_URL,
                params={
                    "fields": "id,name,email,picture.type(large)",
                    "access_token": access_token,
                },
                timeout=10,
            )

            if userinfo_resp.status_code != 200:
                logger.error("Facebook userinfo fetch failed: %s", userinfo_resp.text)
                return None, "Không thể lấy thông tin tài khoản Facebook."

            userinfo = userinfo_resp.json()
            avatar_url = None
            if "picture" in userinfo and "data" in userinfo["picture"]:
                avatar_url = userinfo["picture"]["data"].get("url")

            email = userinfo.get("email") or f"fb_{userinfo.get('id')}@facebook.com"

            return {
                "id": userinfo.get("id"),
                "email": email,
                "name": userinfo.get("name") or "Người Dùng Facebook",
                "picture": avatar_url,
            }, None

        except requests.RequestException as e:
            logger.error("Network error during Facebook OAuth: %s", str(e))
            return None, "Lỗi kết nối tới máy chủ Facebook."
