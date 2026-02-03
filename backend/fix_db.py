import asyncio
from sqlalchemy import text
from app.core.database import engine

async def fix_schema():
    print("Connecting to database...")
    async with engine.begin() as conn:
        print("Checking 'books' table schema...")
        try:
            # Attempt to add 'rolling_consensus' column if it doesn't exist
            # Note: IF NOT EXISTS is PostgreSQL syntax.
            await conn.execute(text("ALTER TABLE books ADD COLUMN IF NOT EXISTS rolling_consensus TEXT;"))
            print("Successfully added/verified 'rolling_consensus' column.")
            
            # Also check average_rating just in case
            await conn.execute(text("ALTER TABLE books ADD COLUMN IF NOT EXISTS average_rating FLOAT DEFAULT 0.0;"))
            print("Successfully added/verified 'average_rating' column.")

        except Exception as e:
            print(f"Error modifying books table: {e}")

    print("Schema fix attempt complete.")

if __name__ == "__main__":
    asyncio.run(fix_schema())
