"""
Database Connection Test Script
Tests the PostgreSQL connection to Neon database
"""
import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_database_connection():
    """Test the database connection using the DATABASE_URL from .env"""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("❌ ERROR: DATABASE_URL not found in .env file")
        return False
    
    print("🔍 Testing database connection...")
    print(f"📍 Host: {database_url.split('@')[1].split('/')[0]}")
    print(f"📊 Database: {database_url.split('/')[-1].split('?')[0]}")
    print()
    
    try:
        # Attempt to connect
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Test query to get PostgreSQL version
        cursor.execute("SELECT version();")
        db_version = cursor.fetchone()[0]
        
        # Get current database name
        cursor.execute("SELECT current_database();")
        current_db = cursor.fetchone()[0]
        
        # Get current user
        cursor.execute("SELECT current_user;")
        current_user = cursor.fetchone()[0]
        
        # Count tables
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_schema = 'public';
        """)
        table_count = cursor.fetchone()[0]
        
        # List tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        # Success!
        print("✅ Connection Successful!")
        print("=" * 60)
        print(f"📦 Database: {current_db}")
        print(f"👤 User: {current_user}")
        print(f"📋 Tables: {table_count} table(s) found")
        
        if tables:
            print("\nExisting tables:")
            for table in tables:
                print(f"  • {table[0]}")
        else:
            print("\n⚠️  No tables found in the database (this is normal for a new database)")
        
        print("=" * 60)
        print(f"🗂️  PostgreSQL Version:")
        print(f"  {db_version[:100]}...")
        
        # Close connection
        cursor.close()
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print("❌ Connection Failed - Operational Error")
        print(f"Error: {e}")
        return False
    except psycopg2.Error as e:
        print("❌ Connection Failed - Database Error")
        print(f"Error: {e}")
        return False
    except Exception as e:
        print("❌ Connection Failed - Unexpected Error")
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 Neon PostgreSQL Connection Test")
    print("=" * 60)
    print()
    
    success = test_database_connection()
    
    print()
    if success:
        print("✨ Database is ready to use!")
    else:
        print("⚠️  Please check your DATABASE_URL and try again")
    print()
