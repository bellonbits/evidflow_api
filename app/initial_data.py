#!/usr/bin/env python3
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models import User, UserRole
from app.auth_utils import get_password_hash

async def create_initial_admin():
    """Create initial admin user if no users exist"""
    async with AsyncSessionLocal() as session:
        # Check if any users exist
        result = await session.execute(select(User))
        existing_users = result.scalars().all()
        
        if not existing_users:
            # Create admin user
            admin_user = User(
                email="admin@evidflow.com",
                hashed_password=get_password_hash("admin123"),
                full_name="System Administrator",
                role=UserRole.ADMIN
            )
            
            session.add(admin_user)
            await session.commit()
            await session.refresh(admin_user)
            print("✅ Initial admin user created!")
            print(f"   Email: admin@evidflow.com")
            print(f"   Password: admin123")
            print(f"   Role: {UserRole.ADMIN}")
        else:
            print(f"✅ {len(existing_users)} user(s) already exist in database")
        
        # Also create a demo MEAL officer
        result = await session.execute(select(User).where(User.email == "meal@evidflow.com"))
        meal_user = result.scalar_one_or_none()
        
        if not meal_user:
            meal_user = User(
                email="meal@evidflow.com",
                hashed_password=get_password_hash("meal123"),
                full_name="MEAL Officer",
                role=UserRole.MEAL_OFFICER
            )
            session.add(meal_user)
            await session.commit()
            print("✅ Demo MEAL officer user created!")
            print(f"   Email: meal@evidflow.com")
            print(f"   Password: meal123")
            print(f"   Role: {UserRole.MEAL_OFFICER}")

if __name__ == "__main__":
    asyncio.run(create_initial_admin())
