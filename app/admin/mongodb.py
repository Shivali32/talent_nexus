# -*- encoding: utf-8 -*-
"""
MongoDB Connection Utility
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from bson import ObjectId
import os
import logging

# Disable PyMongo's verbose logging (heartbeat messages)
logging.getLogger('pymongo').setLevel(logging.WARNING)
logging.getLogger('pymongo.serverSelection').setLevel(logging.WARNING)
logging.getLogger('pymongo.topology').setLevel(logging.WARNING)
logging.getLogger('pymongo.connection').setLevel(logging.WARNING)

# MongoDB connection string
MONGO_URI = "mongodb+srv://root:root@talent-nexus.g8stfhr.mongodb.net/?appName=talent-nexus"
DATABASE_NAME = "talent_nexus"
COLLECTION_NAME = "jobs"

class MongoDB:
    _client = None
    _db = None
    
    @classmethod
    def get_client(cls):
        if cls._client is None:
            cls._client = MongoClient(MONGO_URI)
        return cls._client
    
    @classmethod
    def get_database(cls):
        if cls._db is None:
            client = cls.get_client()
            cls._db = client[DATABASE_NAME]
        return cls._db
    
    @classmethod
    def get_collection(cls, collection_name=COLLECTION_NAME):
        db = cls.get_database()
        return db[collection_name]
    
    @classmethod
    def close(cls):
        if cls._client:
            cls._client.close()
            cls._client = None
            cls._db = None

def convert_objectid_to_str(obj):
    """Convert ObjectId to string in a dictionary, handle numeric types"""
    if isinstance(obj, dict):
        result = {}
        for k, v in obj.items():
            # Handle special MongoDB numeric types
            if isinstance(v, (int, float)):
                result[k] = v
            else:
                result[k] = convert_objectid_to_str(v)
        return result
    elif isinstance(obj, list):
        return [convert_objectid_to_str(item) for item in obj]
    elif isinstance(obj, ObjectId):
        return str(obj)
    return obj
