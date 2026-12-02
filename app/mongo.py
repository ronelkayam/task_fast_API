from pymongo import MongoClient
from pymongo.collection import Collection

from app.config import settings


mongo_client = MongoClient(settings.MONGO_URI)
mongo_db = mongo_client[settings.MONGO_DB_NAME]
task_logs_collection:Collection = mongo_db["task_logs"]


