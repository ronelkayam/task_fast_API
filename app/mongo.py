from pymongo import MongoClient
from pymongo.collection import Collection

from app.config import settings


mongo_client = MongoClient(settings.mongo_url)
mongo_db = mongo_client[settings.mongo_db_name]
task_logs_collection:Collection = mongo_db["task_logs"]


