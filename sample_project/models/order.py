"""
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
