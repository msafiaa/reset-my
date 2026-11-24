import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    WEATHER_API_URL = os.getenv(
        "WEATHER_API_URL",
        "https://api.data.gov.my/weather"
    )

    POWERBI_EMBED_URL = os.getenv(
        "POWERBI_EMBED_URL",
        ""
    )