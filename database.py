import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name="dry_cleaning.db"):
        self.db_name = db_name
        self.connection = None
        self.cursor = None
        self.initialize_database()
    
    def connect(self):
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()
        return self.connection
    
    def disconnect(self):
        if self.connection:
            self.connection.close()
    
    def initialize_database(self):
        self.connect()
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            birthday TEXT,
            balance REAL DEFAULT 0.0,
            points INTEGER DEFAULT 0,
            join_date TEXT DEFAULT CURRENT_DATE,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            points_earned INTEGER DEFAULT 0,
            description TEXT,
            transaction_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members (id)
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coupon_code TEXT UNIQUE NOT NULL,
            coupon_type TEXT NOT NULL,
            discount_amount REAL NOT NULL,
            minimum_spend REAL DEFAULT 0.0,
            valid_from TEXT NOT NULL,
            valid_to TEXT NOT NULL,
            quantity INTEGER DEFAULT 1,
            issued_count INTEGER DEFAULT 0,
            used_count INTEGER DEFAULT 0,
            description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS member_coupons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            coupon_id INTEGER NOT NULL,
            status TEXT DEFAULT 'active',
            issued_date TEXT DEFAULT CURRENT_TIMESTAMP,
            used_date TEXT,
            FOREIGN KEY (member_id) REFERENCES members (id),
            FOREIGN KEY (coupon_id) REFERENCES coupons (id)
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS garment_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            garment_type TEXT NOT NULL,
            garment_name TEXT NOT NULL,
            color TEXT,
            fabric TEXT,
            service_type TEXT NOT NULL,
            service_price REAL NOT NULL,
            status TEXT DEFAULT 'received',
            received_date TEXT DEFAULT CURRENT_TIMESTAMP,
            expected_delivery_date TEXT,
            actual_delivery_date TEXT,
            notes TEXT,
            FOREIGN KEY (member_id) REFERENCES members (id)
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS points_exchange (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            exchange_type TEXT NOT NULL,
            points_used INTEGER NOT NULL,
            description TEXT,
            exchange_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members (id)
        )
        ''')
        
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS birthday_reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            reminder_date TEXT NOT NULL,
            reminder_type TEXT DEFAULT 'birthday',
            status TEXT DEFAULT 'pending',
            message_sent TEXT,
            FOREIGN KEY (member_id) REFERENCES members (id)
        )
        ''')
        
        self.cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_members_phone ON members (phone)
        ''')
        
        self.cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_transactions_member_id ON transactions (member_id)
        ''')
        
        self.cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_garment_records_member_id ON garment_records (member_id)
        ''')
        
        self.connection.commit()
        self.disconnect()
    
    def execute_query(self, query, params=None, commit=False):
        self.connect()
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            
            if commit:
                self.connection.commit()
                return self.cursor.lastrowid
            else:
                return self.cursor.fetchall()
        finally:
            self.disconnect()
    
    def execute_many(self, query, params_list):
        self.connect()
        try:
            self.cursor.executemany(query, params_list)
            self.connection.commit()
        finally:
            self.disconnect()

db = Database()
