"""
Validation utilities for the e-commerce system.
"""
import re
from typing import Optional


def validate_email(email: str) -> bool:
    """Validate an email address format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_price(price: float) -> bool:
    """Validate that a price is positive."""
    return price > 0


def validate_stock(stock: int) -> bool:
    """Validate that stock is non-negative."""
    return stock >= 0


def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
    """Sanitize a string by removing dangerous characters."""
    # Remove common SQL injection patterns
    sanitized = re.sub(r'[;'"\\]', '', text)
    
    if max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass
