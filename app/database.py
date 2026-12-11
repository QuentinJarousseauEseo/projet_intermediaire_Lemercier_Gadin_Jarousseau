from pymongo import MongoClient
from neo4j import GraphDatabase
from app.config import settings


class DatabaseManager:
    def __init__(self) -> None:
        self.mongo_client: MongoClient | None = None
        self.neo4j_driver = None

    def connect(self) -> None:
        self.mongo_client = MongoClient(settings.mongo_uri)
        self.neo4j_driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password),
        )
        self.neo4j_driver.verify_connectivity()

    def close(self) -> None:
        if self.mongo_client is not None:
            self.mongo_client.close()
        if self.neo4j_driver is not None:
            self.neo4j_driver.close()

    def get_movies_collection(self):
        if self.mongo_client is None:
            raise RuntimeError("MongoDB n'est pas connecté.")
        return self.mongo_client[settings.mongo_db_name][settings.mongo_collection_name]


db_manager = DatabaseManager()