from config.config import config
from databases import Database
from sqlalchemy import MetaData


database = Database(config.DATABASE_URL)
metadata = MetaData()