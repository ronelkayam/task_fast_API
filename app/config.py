from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SQL_DB_NAME: str
    SQL_HOST: str
    SQL_DRIVER: str

    MONGO_URI: str
    MONGO_DB_NAME: str

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


    @property
    def sql_server_url(self):
        return (
            f"mssql+pyodbc://@{self.SQL_HOST}/{self.SQL_DB_NAME}"
            f"?driver={self.SQL_DRIVER.replace(' ', '+')}"
            "&trusted_connection=yes"
        )


settings = Settings()