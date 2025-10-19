import psycopg2
from psycopg2.extras import RealDictCursor
import os
import json
from datetime import datetime
from contextlib import contextmanager

class Database:
    """Handles all database operations for watchlist and saved reports"""
    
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
    
    # Watchlist operations
    def add_to_watchlist(self, ticker, notes=""):
        """Add a ticker to the watchlist"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            try:
                cursor.execute(
                    "INSERT INTO watchlist (ticker, notes) VALUES (%s, %s) RETURNING id",
                    (ticker.upper(), notes)
                )
                return cursor.fetchone()['id']
            except psycopg2.IntegrityError:
                # Ticker already exists, rollback and update instead
                conn.rollback()
                cursor.execute(
                    "UPDATE watchlist SET last_updated = %s, notes = %s WHERE ticker = %s RETURNING id",
                    (datetime.now(), notes, ticker.upper())
                )
                conn.commit()
                return cursor.fetchone()['id']
    
    def get_watchlist(self):
        """Get all tickers in the watchlist"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT * FROM watchlist ORDER BY last_updated DESC")
            return cursor.fetchall()
    
    def remove_from_watchlist(self, ticker):
        """Remove a ticker from the watchlist"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("DELETE FROM watchlist WHERE ticker = %s", (ticker.upper(),))
    
    def update_watchlist_notes(self, ticker, notes):
        """Update notes for a watchlist item"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "UPDATE watchlist SET notes = %s, last_updated = %s WHERE ticker = %s",
                (notes, datetime.now(), ticker.upper())
            )
    
    # Saved reports operations
    def save_report(self, ticker, report_data):
        """Save or update an analysis report"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            try:
                cursor.execute(
                    "INSERT INTO saved_reports (ticker, report_data) VALUES (%s, %s) RETURNING id",
                    (ticker.upper(), json.dumps(report_data))
                )
                return cursor.fetchone()['id']
            except psycopg2.IntegrityError:
                # Report already exists, rollback and update instead
                conn.rollback()
                cursor.execute(
                    "UPDATE saved_reports SET report_data = %s, created_at = %s WHERE ticker = %s RETURNING id",
                    (json.dumps(report_data), datetime.now(), ticker.upper())
                )
                conn.commit()
                return cursor.fetchone()['id']
    
    def get_saved_report(self, ticker):
        """Get a saved report for a ticker"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute(
                "SELECT * FROM saved_reports WHERE ticker = %s",
                (ticker.upper(),)
            )
            result = cursor.fetchone()
            if result:
                # JSONB data is already parsed by psycopg2, only parse if it's still a string
                if isinstance(result['report_data'], str):
                    result['report_data'] = json.loads(result['report_data'])
            return result
    
    def get_all_saved_reports(self):
        """Get all saved reports"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT ticker, created_at FROM saved_reports ORDER BY created_at DESC")
            return cursor.fetchall()
    
    def delete_saved_report(self, ticker):
        """Delete a saved report"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("DELETE FROM saved_reports WHERE ticker = %s", (ticker.upper(),))
    
    def is_ticker_in_watchlist(self, ticker):
        """Check if a ticker is in the watchlist"""
        with self.get_connection() as conn:
            cursor = self.get_cursor(conn)
            cursor.execute("SELECT COUNT(*) as count FROM watchlist WHERE ticker = %s", (ticker.upper(),))
            return cursor.fetchone()['count'] > 0
