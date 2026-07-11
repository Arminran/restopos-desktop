# database.py
import sqlite3
import json
from datetime import datetime


class Database:
    def __init__(self):
        self.db_name = 'restaurant.db'
        self.create_tables()
        try:
            with self._get_connection() as conn:
                conn.cursor().execute("ALTER TABLE products ADD COLUMN is_active INTEGER DEFAULT 1;")
                conn.commit()
        except sqlite3.OperationalError:
            pass

    def _get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def create_tables(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()


            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS restaurants
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               name
                               TEXT
                               UNIQUE
                               NOT
                               NULL,
                               created_at
                               TEXT
                               DEFAULT
                               CURRENT_TIMESTAMP
                           )
                           ''')


            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS products
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               restaurant_id
                               INTEGER,
                               name
                               TEXT
                               NOT
                               NULL,
                               price
                               REAL
                               NOT
                               NULL,
                               is_active
                               INTEGER
                               DEFAULT
                               1,
                               FOREIGN
                               KEY
                           (
                               restaurant_id
                           ) REFERENCES restaurants
                           (
                               id
                           ) ON DELETE CASCADE
                               )
                           ''')


            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS invoices
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               invoice_number
                               TEXT
                               UNIQUE
                               NOT
                               NULL,
                               restaurant_name
                               TEXT
                               NOT
                               NULL,
                               items
                               TEXT
                               NOT
                               NULL,
                               total_price
                               REAL
                               NOT
                               NULL,
                               created_at
                               TEXT
                               NOT
                               NULL
                           )
                           ''')
            conn.commit()


    def add_restaurant(self, name):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('INSERT INTO restaurants (name) VALUES (?)', (name,))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_restaurants(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id, name FROM restaurants ORDER BY id DESC')
            return cursor.fetchall()

    def delete_restaurant(self, restaurant_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM restaurants WHERE id = ?', (restaurant_id,))
            conn.commit()


    def add_product(self, name, price, restaurant_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO products (name, price, restaurant_id) VALUES (?, ?, ?)',
                (name, price, restaurant_id)
            )
            conn.commit()

    def get_products(self, restaurant_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT id, name, price FROM products WHERE restaurant_id = ? AND is_active = 1 ORDER BY id DESC',
                (restaurant_id,)
            )
            return cursor.fetchall()

    def delete_product(self, product_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('UPDATE products SET is_active = 0 WHERE id = ?', (product_id,))
            conn.commit()


    def add_invoice(self, restaurant_name, items, total):
        invoice_number = f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        items_json = json.dumps(items, ensure_ascii=False)
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                           INSERT INTO invoices (invoice_number, restaurant_name, items, total_price, created_at)
                           VALUES (?, ?, ?, ?, ?)
                           ''', (invoice_number, restaurant_name, items_json, total, created_at))
            conn.commit()
        return {"number": invoice_number}

    def get_invoices(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT invoice_number, restaurant_name, total_price, created_at FROM invoices ORDER BY id DESC')
            return cursor.fetchall()