import os

REQUIRED = ["S3_ENDPOINT", "S3_ACCESS_KEY", "S3_SECRET_KEY", "S3_BUCKET"]


class StorageConfig:
    """Настройки подключения к хранилищу берутся только из переменных окружения."""

    def __init__(self):
        missing = [name for name in REQUIRED if not os.getenv(name)]
        if missing:
            raise RuntimeError("Не заданы переменные окружения: " + ", ".join(missing))
        self.endpoint = os.getenv("S3_ENDPOINT")
        self.access_key = os.getenv("S3_ACCESS_KEY")
        self.secret_key = os.getenv("S3_SECRET_KEY")
        self.bucket = os.getenv("S3_BUCKET")
        self.region = os.getenv("S3_REGION", "us-east-1")
