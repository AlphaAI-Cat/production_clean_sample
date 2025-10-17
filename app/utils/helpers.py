"""
Helper utilities for common operations.
Provides reusable helper functions.
"""

from datetime import datetime, timedelta
from typing import Any, Optional
import hashlib
import secrets


class Helpers:
    """Collection of helper utilities."""

    @staticmethod
    def generate_random_string(length: int = 32) -> str:
        """
        Generate a random string.
        
        Args:
            length: Length of the string
            
        Returns:
            Random string
        """
        return secrets.token_urlsafe(length)

    @staticmethod
    def generate_random_code(length: int = 6) -> str:
        """
        Generate a random numeric code.
        
        Args:
            length: Length of the code
            
        Returns:
            Random numeric code
        """
        return ''.join([str(secrets.randbelow(10)) for _ in range(length)])

    @staticmethod
    def hash_string(text: str) -> str:
        """
        Generate SHA-256 hash of a string.
        
        Args:
            text: Text to hash
            
        Returns:
            Hexadecimal hash string
        """
        return hashlib.sha256(text.encode()).hexdigest()

    @staticmethod
    def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
        """
        Format datetime object to string.
        
        Args:
            dt: Datetime object
            format_str: Format string
            
        Returns:
            Formatted datetime string
        """
        return dt.strftime(format_str)

    @staticmethod
    def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> datetime:
        """
        Parse datetime string to datetime object.
        
        Args:
            dt_str: Datetime string
            format_str: Format string
            
        Returns:
            Datetime object
        """
        return datetime.strptime(dt_str, format_str)

    @staticmethod
    def get_utc_now() -> datetime:
        """Get current UTC datetime."""
        return datetime.utcnow()

    @staticmethod
    def add_days(dt: datetime, days: int) -> datetime:
        """
        Add days to a datetime.
        
        Args:
            dt: Datetime object
            days: Number of days to add
            
        Returns:
            New datetime object
        """
        return dt + timedelta(days=days)

    @staticmethod
    def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
        """
        Truncate string to maximum length.
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            suffix: Suffix to add if truncated
            
        Returns:
            Truncated string
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix

    @staticmethod
    def chunk_list(lst: list, chunk_size: int) -> list[list]:
        """
        Split list into chunks.
        
        Args:
            lst: List to chunk
            chunk_size: Size of each chunk
            
        Returns:
            List of chunks
        """
        return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

    @staticmethod
    def flatten_dict(d: dict, parent_key: str = '', sep: str = '.') -> dict:
        """
        Flatten nested dictionary.
        
        Args:
            d: Dictionary to flatten
            parent_key: Parent key prefix
            sep: Separator between keys
            
        Returns:
            Flattened dictionary
        """
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(Helpers.flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)

    @staticmethod
    def safe_get(d: dict, key: str, default: Any = None) -> Any:
        """
        Safely get value from dictionary with nested key support.
        
        Args:
            d: Dictionary
            key: Key path (e.g., "user.profile.name")
            default: Default value if key not found
            
        Returns:
            Value or default
        """
        keys = key.split('.')
        value = d
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value

