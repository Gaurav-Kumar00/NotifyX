from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "notifyx"

    kafka_broker: str = "giving-troll-9458-us1-kafka.upstash.io:9092"
    kafka_username: str = ""
    kafka_password: str = ""
    kafka_ingest_topic: str = "notifications.send-notification"
    kafka_process_topic: str = "notifications.created"


@lru_cache
def get_settings() -> Settings:
    return Settings()
