#!/usr/bin/env python3
import asyncio
import argparse
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models import User, UserRole
from app.auth_utils import get_password_hash

async def create_user(email: str, password: str, full_name: str, role: UserRole):
    """Create a new user"""
    async with AsyncSessionLocal() as session:
        # Check if user already exists
        result = await session.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"❌ User with email {email} already exists!")
            return False
        
        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            role=role
        )
        
        session.add(user)
        await session.commit()
        await session.refresh(user)
        
        print(f"✅ User created successfully!")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
        print(f"   Name: {full_name}")
        print(f"   Role: {role}")
        return True

async def list_users():
    """List all users"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        print(f"📋 Found {len(users)} user(s):")
        for user in users:
            print(f"   - {user.email} ({user.full_name}) - {user.role}")

async def delete_user(email: str):
    """Delete a user by email"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        
        if not user:
            print(f"❌ User with email {email} not found!")
            return False
        
        await session.delete(user)
        await session.commit()
        print(f"✅ User {email} deleted successfully!")
        return True

def main():
    parser = argparse.ArgumentParser(description="Evid Flow User Management")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Create user command
    create_parser = subparsers.add_parser("createuser", help="Create a new user")
    create_parser.add_argument("--email", required=True, help="User email")
    create_parser.add_argument("--password", required=True, help="User password")
    create_parser.add_argument("--name", required=True, help="Full name")
    create_parser.add_argument("--role", choices=["admin", "meal_officer", "donor_view"], 
                             default="meal_officer", help="User role")
    
    # List users command
    subparsers.add_parser("listusers", help="List all users")
    
    # Delete user command
    delete_parser = subparsers.add_parser("deleteuser", help="Delete a user")
    delete_parser.add_argument("--email", required=True, help="User email to delete")
    
    args = parser.parse_args()
    
    if args.command == "createuser":
        role_map = {
            "admin": UserRole.ADMIN,
            "meal_officer": UserRole.MEAL_OFFICER,
            "donor_view": UserRole.DONOR_VIEW
        }
        asyncio.run(create_user(args.email, args.password, args.name, role_map[args.role]))
    
    elif args.command == "listusers":
        asyncio.run(list_users())
    
    elif args.command == "deleteuser":
        asyncio.run(delete_user(args.email))
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
