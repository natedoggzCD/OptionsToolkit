import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime
from contextlib import contextmanager

class Database:
    """Handles all database operations"""
    
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable is not set")
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = psycopg2.connect(self.database_url)
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def get_cursor(self, conn):
        """Get a cursor that returns dictionaries"""
        return conn.cursor(cursor_factory=RealDictCursor)
    
    # Portfolio operations
    def create_portfolio(self, name, description=""):
        """Create a new portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "INSERT INTO portfolios (name, description) VALUES (%s, %s) RETURNING id",
                (name, description)
            )
            return cursor.fetchone()['id']
    
    def get_portfolios(self):
        """Get all portfolios"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT * FROM portfolios ORDER BY created_at DESC")
            return cursor.fetchall()
    
    def get_portfolio(self, portfolio_id):
        """Get a specific portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT * FROM portfolios WHERE id = %s", (portfolio_id,))
            return cursor.fetchone()
    
    def update_portfolio(self, portfolio_id, name, description):
        """Update a portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "UPDATE portfolios SET name = %s, description = %s, updated_at = %s WHERE id = %s",
                (name, description, datetime.now(), portfolio_id)
            )
    
    def delete_portfolio(self, portfolio_id):
        """Delete a portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("DELETE FROM portfolios WHERE id = %s", (portfolio_id,))
    
    # Position operations
    def add_position(self, portfolio_id, ticker, option_type, strategy_type, strike_price, 
                     expiration_date, quantity, entry_price, notes=""):
        """Add a new position to a portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                """INSERT INTO positions 
                   (portfolio_id, ticker, option_type, strategy_type, strike_price, 
                    expiration_date, quantity, entry_price, notes)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (portfolio_id, ticker, option_type, strategy_type, strike_price, 
                 expiration_date, quantity, entry_price, notes)
            )
            return cursor.fetchone()['id']
    
    def get_portfolio_positions(self, portfolio_id):
        """Get all positions in a portfolio"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "SELECT * FROM positions WHERE portfolio_id = %s ORDER BY created_at DESC",
                (portfolio_id,)
            )
            return cursor.fetchall()
    
    def get_position(self, position_id):
        """Get a specific position"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT * FROM positions WHERE id = %s", (position_id,))
            return cursor.fetchone()
    
    def update_position(self, position_id, quantity=None, entry_price=None, strike_price=None, 
                       expiration_date=None, notes=None, current_price=None):
        """Update position fields"""
        fields_to_update = []
        values = []
        
        if quantity is not None:
            fields_to_update.append("quantity = %s")
            values.append(quantity)
        if entry_price is not None:
            fields_to_update.append("entry_price = %s")
            values.append(entry_price)
        if strike_price is not None:
            fields_to_update.append("strike_price = %s")
            values.append(strike_price)
        if expiration_date is not None:
            fields_to_update.append("expiration_date = %s")
            values.append(expiration_date)
        if notes is not None:
            fields_to_update.append("notes = %s")
            values.append(notes)
        if current_price is not None:
            fields_to_update.append("current_price = %s")
            values.append(current_price)
        
        if not fields_to_update:
            return
        
        fields_to_update.append("updated_at = %s")
        values.append(datetime.now())
        values.append(position_id)
        
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            query = f"UPDATE positions SET {', '.join(fields_to_update)} WHERE id = %s"
            cursor.execute(query, values)
    
    def update_position_price(self, position_id, current_price):
        """Update the current price of a position"""
        self.update_position(position_id, current_price=current_price)
    
    def delete_position(self, position_id):
        """Delete a position"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("DELETE FROM positions WHERE id = %s", (position_id,))
    
    # Alert operations
    def create_alert(self, ticker, alert_type, metric_name, threshold_value, comparison_operator):
        """Create a new alert"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                """INSERT INTO alerts 
                   (ticker, alert_type, metric_name, threshold_value, comparison_operator)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (ticker, alert_type, metric_name, threshold_value, comparison_operator)
            )
            return cursor.fetchone()['id']
    
    def get_active_alerts(self, ticker=None):
        """Get all active alerts, optionally filtered by ticker"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            if ticker:
                cursor.execute(
                    "SELECT * FROM alerts WHERE is_active = TRUE AND ticker = %s ORDER BY created_at DESC",
                    (ticker,)
                )
            else:
                cursor.execute("SELECT * FROM alerts WHERE is_active = TRUE ORDER BY created_at DESC")
            return cursor.fetchall()
    
    def get_alert(self, alert_id):
        """Get a specific alert"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT * FROM alerts WHERE id = %s", (alert_id,))
            return cursor.fetchone()
    
    def update_alert(self, alert_id, threshold_value=None, comparison_operator=None, is_active=None):
        """Update alert fields"""
        fields_to_update = []
        values = []
        
        if threshold_value is not None:
            fields_to_update.append("threshold_value = %s")
            values.append(threshold_value)
        if comparison_operator is not None:
            fields_to_update.append("comparison_operator = %s")
            values.append(comparison_operator)
        if is_active is not None:
            fields_to_update.append("is_active = %s")
            values.append(is_active)
        
        if not fields_to_update:
            return
        
        values.append(alert_id)
        
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            query = f"UPDATE alerts SET {', '.join(fields_to_update)} WHERE id = %s"
            cursor.execute(query, values)
    
    def deactivate_alert(self, alert_id):
        """Deactivate an alert"""
        self.update_alert(alert_id, is_active=False)
    
    def delete_alert(self, alert_id):
        """Delete an alert"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("DELETE FROM alerts WHERE id = %s", (alert_id,))
    
    def update_alert_check_time(self, alert_id):
        """Update the last checked time for an alert"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "UPDATE alerts SET last_checked_at = %s WHERE id = %s",
                (datetime.now(), alert_id)
            )
    
    def add_alert_history(self, alert_id, ticker, metric_name, metric_value, threshold_value, message):
        """Add an entry to alert history"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                """INSERT INTO alert_history 
                   (alert_id, ticker, metric_name, metric_value, threshold_value, message)
                   VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
                (alert_id, ticker, metric_name, metric_value, threshold_value, message)
            )
            return cursor.fetchone()['id']
    
    def get_recent_alerts(self, limit=10):
        """Get recent triggered alerts"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "SELECT * FROM alert_history ORDER BY triggered_at DESC LIMIT %s",
                (limit,)
            )
            return cursor.fetchall()
