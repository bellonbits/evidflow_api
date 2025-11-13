from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from sqlmodel import select
from app.config import settings
from app.models import User, UserRole
from app.auth_utils import get_password_hash

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True
)

# Create async session factory
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    
    # Create initial admin user after tables are created
    await create_initial_admin()

async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def create_initial_admin():
    """Create initial admin user if no users exist"""
    async with AsyncSessionLocal() as session:
        try:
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
                print("✅ Initial admin user created!")
                print(f"   Email: admin@evidflow.com")
                print(f"   Password: admin123")
                print(f"   Role: {UserRole.ADMIN}")
            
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
                
        except Exception as e:
            print(f"⚠️  Could not create initial users: {e}")
            # This might happen on first run if tables don't exist yet
            pass
