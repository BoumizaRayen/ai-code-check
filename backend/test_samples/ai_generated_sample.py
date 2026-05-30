"""
Module for managing user authentication.

This module provides functions and classes for handling user authentication,
including registration, login, and token management.
"""

import os
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class AuthenticationManager:
    """
    Manages user authentication operations.

    This class provides methods for user registration, login,
    and JWT token management.

    Attributes:
        secret_key: The secret key used for token generation.
        token_expiry: The duration for which tokens remain valid.
        users: A dictionary storing registered users.
    """

    def __init__(self, secret_key: str, token_expiry: int = 3600) -> None:
        """
        Initialize the AuthenticationManager.

        Args:
            secret_key: The secret key for token generation.
            token_expiry: Token expiration time in seconds. Defaults to 3600.

        Returns:
            None
        """
        self.secret_key = secret_key
        self.token_expiry = token_expiry
        self.users: Dict[str, Dict] = {}
        logger.info("AuthenticationManager initialized successfully")

    def register_user(self, username: str, password: str, email: str) -> Dict:
        """
        Register a new user in the system.

        Args:
            username: The desired username for the new user.
            password: The password for the new user.
            email: The email address of the new user.

        Returns:
            A dictionary containing user information.

        Raises:
            ValueError: If the username already exists.
        """
        if username in self.users:
            raise ValueError(f"User '{username}' already exists")

        hashed_password = self._hash_password(password)
        user_data = {
            "username": username,
            "email": email,
            "password_hash": hashed_password,
            "created_at": datetime.utcnow().isoformat(),
            "is_active": True,
        }
        self.users[username] = user_data
        logger.info(f"User '{username}' registered successfully")
        return {"username": username, "email": email, "status": "registered"}

    def login(self, username: str, password: str) -> Optional[str]:
        """
        Authenticate a user and return a token.

        Args:
            username: The username to authenticate.
            password: The password to verify.

        Returns:
            A JWT token string if authentication is successful, None otherwise.
        """
        try:
            user = self.users.get(username)
            if user is None:
                logger.warning(f"Login attempt for non-existent user: {username}")
                return None

            if not self._verify_password(password, user["password_hash"]):
                logger.warning(f"Failed login attempt for user: {username}")
                return None

            token = self._generate_token(username)
            logger.info(f"User '{username}' logged in successfully")
            return token
        except Exception as e:
            logger.error(f"Error during login: {str(e)}")
            return None

    def _hash_password(self, password: str) -> str:
        """
        Hash a password using SHA-256.

        Args:
            password: The plain text password to hash.

        Returns:
            The hashed password as a hexadecimal string.
        """
        return hashlib.sha256(password.encode()).hexdigest()

    def _verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash.

        Args:
            password: The plain text password to verify.
            password_hash: The stored hash to compare against.

        Returns:
            True if the password matches, False otherwise.
        """
        return self._hash_password(password) == password_hash

    def _generate_token(self, username: str) -> str:
        """
        Generate a simple authentication token.

        Args:
            username: The username to include in the token.

        Returns:
            A string token for authentication.
        """
        timestamp = datetime.utcnow().isoformat()
        token_data = f"{username}:{timestamp}:{self.secret_key}"
        return hashlib.sha256(token_data.encode()).hexdigest()

    def get_all_users(self) -> List[Dict]:
        """
        Retrieve a list of all registered users.

        Returns:
            A list of dictionaries containing user information.
        """
        return [
            {"username": u, "email": d["email"], "created_at": d["created_at"]}
            for u, d in self.users.items()
        ]


# Example usage
if __name__ == "__main__":
    auth = AuthenticationManager(secret_key="my-secret-key")
    auth.register_user("john", "password123", "john@example.com")
    token = auth.login("john", "password123")
    print(f"Token: {token}")
    print(f"Users: {auth.get_all_users()}")
