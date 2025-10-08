"""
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
