from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_env: str = "dev"
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_embed_model: str = "nomic-embed-text"

    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "stock_research"

    data_raw_dir: str = "/app/data/raw"
    data_processed_dir: str = "/app/data/processed"

    chunk_size: int = 900
    chunk_overlap: int = 120
    top_k: int = 6

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
