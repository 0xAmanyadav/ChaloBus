from app.core.database import engine
from sqlalchemy import text

try:
    # Database connection test karne ke liye simple query chalate hain
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        db_version = result.fetchone()[0]
        print("\n✅ SUCCESS: Database connected successfully!")
        print(f"PostgreSQL Version: {db_version}\n")
except Exception as e:
    print("\n❌ ERROR: Could not connect to the database.")
    print(f"Details: {e}\n")