from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlalchemy.orm import sessionmaker
#Database connection school_db
engine=create_async_engine('postgresql+asyncpg://rabbilhasan:@localhost:5432/school_db')
DB_Session= sessionmaker(bind=engine,class_= AsyncSession,expire_on_commit=False)