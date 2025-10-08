# Sample E-Commerce Project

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
