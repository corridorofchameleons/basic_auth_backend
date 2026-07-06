from sqlalchemy import create_engine
from sqlmodel import SQLModel, Session

engine = create_engine('sqlite:///./test.db', echo=False)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

async def get_session():
    async with Session(engine) as session:
        yield session