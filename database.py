from sqlalchemy.orm import DeclarativeBase, sessionmaker
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy import text

# Load database credentials from .env
load_dotenv()

#TEAM:
#create a .env file with your own PostgreSQL credentials (DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME).
#do not upload .env to GitHub
DB_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PWD"),
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

#create engine to make a connection between sqlalchemy and postgresql
engine = create_engine(DB_URL)

#make sessions for database operations(CRUD)
SessionLocal = sessionmaker(bind=engine)

#Base class (sqlalchemy) used to read orm models as db tables
class Base(DeclarativeBase):
    pass



if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
            print("Database connected successfully!")
    except Exception as e:
        print("Database connection failed:", e)