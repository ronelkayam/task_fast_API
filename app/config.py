from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    sql_server_url: str
    mongo_url: str
    mongo_db_name: str = "task_manager_logs"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
