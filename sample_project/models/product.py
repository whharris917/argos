"""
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
