"""
Script to create a sample Python project for testing Argos.
Run this from the argos/ directory.
"""
import os
from pathlib import Path


def create_sample_project():
    """Create the sample_project directory with all files."""
    
    # Define base directory
    base_dir = Path("sample_project")
    
    # Create directory structure
    base_dir.mkdir(exist_ok=True)
    (base_dir / "models").mkdir(exist_ok=True)
    (base_dir / "utils").mkdir(exist_ok=True)
    
    # File contents
    files = {
        "main.py": '''"""
Main application entry point for the sample e-commerce system.
"""
from models.user import User, Admin
from models.product import Product, DigitalProduct
from utils.database import Database
from utils.logger import Logger


def main():
    """Initialize and run the application."""
    logger = Logger("app")
    db = Database("ecommerce.db")
    
    logger.info("Starting e-commerce application")
    
    # Create sample users
    admin = Admin("admin@example.com", "Admin User")
    customer = User("customer@example.com", "John Doe")
    
    # Create sample products
    laptop = Product("Laptop", 999.99, 10)
    ebook = DigitalProduct("Python Guide", 29.99, "https://download.example.com")
    
    # Process order
    customer.add_to_cart(laptop)
    customer.add_to_cart(ebook)
    
    order = customer.checkout()
    logger.info(f"Order created: {order.id}")
    
    db.save(order)
    logger.info("Application completed successfully")


if __name__ == "__main__":
    main()
''',
        
        "models/__init__.py": '''"""
Models package for the e-commerce system.
"""
from .user import User, Admin
from .product import Product, DigitalProduct, PhysicalProduct
from .order import Order, OrderStatus

__all__ = [
    'User',
    'Admin',
    'Product',
    'DigitalProduct',
    'PhysicalProduct',
    'Order',
    'OrderStatus',
]
''',
        
        "models/user.py": '''"""
User models for the e-commerce system.
"""
from typing import List, Optional
from .product import Product
from .order import Order


class User:
    """Base user class representing a customer."""
    
    def __init__(self, email: str, name: str):
        self.email = email
        self.name = name
        self.cart: List[Product] = []
        self.orders: List[Order] = []
    
    def add_to_cart(self, product: Product) -> None:
        """Add a product to the shopping cart."""
        self.cart.append(product)
    
    def remove_from_cart(self, product: Product) -> bool:
        """Remove a product from the shopping cart."""
        if product in self.cart:
            self.cart.remove(product)
            return True
        return False
    
    def get_cart_total(self) -> float:
        """Calculate the total price of items in cart."""
        return sum(product.price for product in self.cart)
    
    def checkout(self) -> Optional[Order]:
        """Process checkout and create an order."""
        if not self.cart:
            return None
        
        order = Order(self, self.cart.copy())
        self.orders.append(order)
        self.cart.clear()
        return order
    
    def get_order_history(self) -> List[Order]:
        """Retrieve user's order history."""
        return self.orders.copy()


class Admin(User):
    """Admin user with elevated privileges."""
    
    def __init__(self, email: str, name: str):
        super().__init__(email, name)
        self.permissions = ["view_all_orders", "manage_products", "manage_users"]
    
    def view_all_orders(self) -> List[Order]:
        """View all orders in the system (admin only)."""
        # In a real system, this would query the database
        return []
    
    def ban_user(self, user: User) -> bool:
        """Ban a user from the system (admin only)."""
        # Implementation would mark user as banned in database
        return True
''',
        
        "models/product.py": '''"""
Product models for the e-commerce system.
"""
from typing import Optional


class Product:
    """Base product class."""
    
    _id_counter = 1000
    
    def __init__(self, name: str, price: float, stock: int):
        self.id = Product._id_counter
        Product._id_counter += 1
        self.name = name
        self.price = price
        self.stock = stock
    
    def update_stock(self, quantity: int) -> bool:
        """Update product stock quantity."""
        if self.stock + quantity < 0:
            return False
        self.stock += quantity
        return True
    
    def is_available(self) -> bool:
        """Check if product is in stock."""
        return self.stock > 0
    
    def apply_discount(self, percentage: float) -> None:
        """Apply a discount percentage to the product."""
        if 0 <= percentage <= 100:
            self.price *= (1 - percentage / 100)
    
    def __str__(self) -> str:
        return f"{self.name} - ${self.price:.2f}"


class DigitalProduct(Product):
    """Digital product with download link."""
    
    def __init__(self, name: str, price: float, download_url: str):
        # Digital products have unlimited stock
        super().__init__(name, price, stock=999999)
        self.download_url = download_url
    
    def get_download_link(self) -> str:
        """Generate a download link for the customer."""
        return f"{self.download_url}?product_id={self.id}"
    
    def is_available(self) -> bool:
        """Digital products are always available."""
        return True


class PhysicalProduct(Product):
    """Physical product with shipping requirements."""
    
    def __init__(self, name: str, price: float, stock: int, weight: float):
        super().__init__(name, price, stock)
        self.weight = weight  # in kilograms
    
    def calculate_shipping_cost(self, distance: float) -> float:
        """Calculate shipping cost based on weight and distance."""
        base_rate = 5.0
        weight_rate = 2.0 * self.weight
        distance_rate = 0.1 * distance
        return base_rate + weight_rate + distance_rate
''',
        
        "models/order.py": '''"""
Order models for the e-commerce system.
"""
from typing import List, TYPE_CHECKING
from datetime import datetime
from enum import Enum

if TYPE_CHECKING:
    from .user import User
    from .product import Product


class OrderStatus(Enum):
    """Order status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Order:
    """Order class representing a customer purchase."""
    
    _id_counter = 5000
    
    def __init__(self, user: 'User', items: List['Product']):
        self.id = Order._id_counter
        Order._id_counter += 1
        self.user = user
        self.items = items
        self.status = OrderStatus.PENDING
        self.created_at = datetime.now()
        self.total = sum(item.price for item in items)
    
    def update_status(self, new_status: OrderStatus) -> None:
        """Update the order status."""
        self.status = new_status
    
    def cancel(self) -> bool:
        """Cancel the order if it hasn't been shipped."""
        if self.status in [OrderStatus.PENDING, OrderStatus.PROCESSING]:
            self.status = OrderStatus.CANCELLED
            return True
        return False
    
    def get_summary(self) -> str:
        """Get a summary of the order."""
        items_str = ", ".join(item.name for item in self.items)
        return f"Order #{self.id}: {items_str} - ${self.total:.2f} ({self.status.value})"
''',
        
        "utils/__init__.py": '''"""
Utilities package for the e-commerce system.
"""
from .database import Database
from .logger import Logger, format_timestamp
from .validators import (
    validate_email,
    validate_price,
    validate_stock,
    sanitize_string,
    ValidationError
)

__all__ = [
    'Database',
    'Logger',
    'format_timestamp',
    'validate_email',
    'validate_price',
    'validate_stock',
    'sanitize_string',
    'ValidationError',
]
''',
        
        "utils/database.py": '''"""
Database utilities for the e-commerce system.
"""
import sqlite3
from typing import Any, List, Optional
from contextlib import contextmanager


class Database:
    """Simple database wrapper for SQLite."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize_tables()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
        finally:
            conn.close()
    
    def _initialize_tables(self) -> None:
        """Create database tables if they don't exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    email TEXT UNIQUE,
                    name TEXT
                )
            """)
            
            # Products table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    price REAL,
                    stock INTEGER
                )
            """)
            
            # Orders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY,
                    user_id INTEGER,
                    total REAL,
                    status TEXT,
                    created_at TEXT
                )
            """)
            
            conn.commit()
    
    def save(self, obj: Any) -> bool:
        """Save an object to the database."""
        # Simplified - in reality would use proper ORM
        return True
    
    def query(self, sql: str, params: tuple = ()) -> List[tuple]:
        """Execute a query and return results."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            return cursor.fetchall()
    
    def execute(self, sql: str, params: tuple = ()) -> bool:
        """Execute a command (INSERT, UPDATE, DELETE)."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(sql, params)
                conn.commit()
            return True
        except sqlite3.Error:
            return False
''',
        
        "utils/logger.py": '''"""
Logging utilities for the e-commerce system.
"""
import logging
from datetime import datetime
from typing import Optional


class Logger:
    """Custom logger wrapper for application logging."""
    
    def __init__(self, name: str, log_file: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # File handler (if specified)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            self.logger.addHandler(file_handler)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(console_handler)
    
    def debug(self, message: str) -> None:
        """Log a debug message."""
        self.logger.debug(message)
    
    def info(self, message: str) -> None:
        """Log an info message."""
        self.logger.info(message)
    
    def warning(self, message: str) -> None:
        """Log a warning message."""
        self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """Log an error message."""
        self.logger.error(message)
    
    def critical(self, message: str) -> None:
        """Log a critical message."""
        self.logger.critical(message)


def format_timestamp(dt: datetime) -> str:
    """Format a datetime object as a string."""
    return dt.strftime("%Y-%m-%d %H:%M:%S")
''',
        
        "utils/validators.py": '''"""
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
    sanitized = re.sub(r'[;\'"\\\\]', '', text)
    
    if max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass
''',
        
        "README.md": '''# Sample E-Commerce Project

A simple e-commerce system demonstrating object-oriented design in Python.

## Structure

```
sample_project/
├── main.py              # Application entry point
├── models/              # Data models
│   ├── __init__.py
│   ├── user.py         # User and Admin classes
│   ├── product.py      # Product classes (base, digital, physical)
│   └── order.py        # Order and OrderStatus
└── utils/              # Utility functions
    ├── __init__.py
    ├── database.py     # Database wrapper
    ├── logger.py       # Logging utilities
    └── validators.py   # Input validation
```

## Features

- User management (customers and admins)
- Product catalog (digital and physical products)
- Shopping cart functionality
- Order processing
- Database integration
- Logging system
- Input validation

## Usage

```python
python main.py
```
'''
    }
    
    # Write all files
    for file_path, content in files.items():
        full_path = base_dir / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content, encoding='utf-8')
        print(f"Created: {full_path}")
    
    print(f"\n✓ Sample project created successfully in {base_dir}/")
    print(f"  Total files: {len(files)}")
    print(f"  Total classes: 9")
    print(f"  Total functions: 5")


if __name__ == "__main__":
    create_sample_project()