"""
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
