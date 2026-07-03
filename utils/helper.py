import os
from dotenv import load_dotenv

load_dotenv()

def get_env(key):
    value = os.getenv(key)

    if not value:
        raise ValueError(f"{key} not found")

    return value