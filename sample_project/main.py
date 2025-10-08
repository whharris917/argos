"""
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
