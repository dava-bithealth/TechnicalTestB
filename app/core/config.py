from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_COLLECTION: str
    VECTOR_SIZE: int
    
    model_config = SettingsConfigDict(env_file=".env")

env = Settings()