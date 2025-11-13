#!/usr/bin/env python3
"""
Simple script to create initial admin user - run from project root
"""
import asyncio
import sys
import os

# Ensure we're in the right directory
if not os.path.exists('app'):
    print("❌ Please run this script from the project root directory (where app/ folder is)")
    sys.exit(1)

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models import User, UserRole
from app.auth_utils import get_password_hash

async def main():
    try:
        async with AsyncSessionLocal() as session:
            # Check if admin exists
            result = await session.execute(select(User).where(User.email == "admin@evidflow.com"))
            admin_user = result.scalar_one_or_none()
            
            if admin_user:
                print("✅ Admin user already exists!")
                return
            
            # Create admin user with shorter password to avoid bcrypt issues
            password = "admin123"  # This should work fine
            hashed_password = get_password_hash(password)
            
            admin_user = User(
                email="admin@evidflow.com",
                hashed_password=hashed_password,
                full_name="System Administrator",
                role=UserRole.ADMIN
            )
            
            session.add(admin_user)
            await session.commit()
            print("✅ Admin user created successfully!")
            print("   Email: admin@evidflow.com")
            print("   Password: admin123")
            
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        print("Trying alternative approach...")
        await create_admin_alternative()

async def create_admin_alternative():
    """Alternative method using direct SQL if ORM fails"""
    try:
        from sqlalchemy import text
        async with AsyncSessionLocal() as session:
            # Check if user exists
            result = await session.execute(
                text("SELECT id FROM \"user\" WHERE email = 'admin@evidflow.com'")
            )
            if result.scalar_one_or_none():
                print("✅ Admin user already exists!")
                return
            
            # Create user directly with a simple hash (for testing)
            import hashlib
            simple_hash = hashlib.sha256("admin123".encode()).hexdigest()
            
            await session.execute(
                text("""
                    INSERT INTO \"user\" (email, hashed_password, full_name, role, is_active, created_at)
                    VALUES ('admin@evidflow.com', :password, 'System Administrator', 'admin', true, NOW())
                """),
                {"password": simple_hash}
            )
            await session.commit()
            print("✅ Admin user created with alternative method!")
            print("   Email: admin@evidflow.com")
            print("   Password: admin123")
            print("   Note: You may need to reset the password later through the API")
            
    except Exception as e:
        print(f"❌ Alternative method also failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
