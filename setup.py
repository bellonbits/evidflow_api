#!/usr/bin/env python3
import subprocess
import sys

def check_imports():
    """Check if all required packages can be imported"""
    packages = [
        'fastapi',
        'uvicorn', 
        'sqlmodel',
        'sqlalchemy',
        'asyncpg',
        'psycopg2',
        'jose',
        'passlib',
        'pandas',
        'groq',
        'httpx',
        'dotenv',
        'alembic',
        'pydantic',
        'pydantic_settings'
    ]
    
    print("Checking package imports...")
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
    
    print("\nSetup complete!")

if __name__ == "__main__":
    check_imports()
