# backend/reset_db.py
"""
AEGIS-9 Database Reset Utility

Drops all tables and reloads schema + seed data.
**WARNING**: This destroys ALL data!

Usage:
    python reset_db.py
"""

from app import create_app
from database import reset_db

if __name__ == '__main__':
    print("=" * 60)
    print("AEGIS-9 DATABASE RESET")
    print("=" * 60)
    print("\n⚠️  WARNING: This will DELETE ALL DATA in the database!")
    print("This includes:")
    print("  - All incidents")
    print("  - All work orders")
    print("  - All crew assignments")
    print("  - All audit logs")
    print("  - All reservations")
    print("\nThe database will be recreated with fresh seed data.\n")
    
    confirm = input("Type 'yes' to continue, anything else to cancel: ")
    
    if confirm.lower() == 'yes':
        print("\nResetting database...")
        app = create_app()
        reset_db(app)
        print("\n✅ Database reset complete!")
        print("✅ Fresh seed data loaded")
        print("\nNow load JSON sample data with:")
        print("    python -m database.load_json_data\n")
    else:
        print("\n❌ Reset cancelled. No changes made.")
