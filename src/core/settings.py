from pydantic_settings import BaseSettings, SettingsConfigDict

from core.logger import get_logger

logger = get_logger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    mongodb_uri: str
    mongodb_database: str
    mongodb_collection: str

    site_url: str
    site_username: str
    site_password: str
    ano_referencia: str
    mes_referencia: str
    dia_referencia: str

    bot_name: str = "web-scraper"
    headless: bool = True


try:
    settings = Settings()
    logger.info("Settings carregado — bot: %s | headless: %s", settings.bot_name, settings.headless)
except Exception as e:
    logger.error("Falha ao carregar settings: %s", e)
    raise
