# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/crypto_bot')
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    COINGECKO_API_KEY = os.getenv('COINGECKO_API_KEY', '')  # Optional
    
    # Game settings
    STARTING_BALANCE = 10000
    MIN_BET = 10
    MAX_BET = 10000
    PRICE_CACHE_TIME = 15  # seconds
    
    # Rate limiting
    COMMAND_COOLDOWN = 2  # seconds
    TRADE_COOLDOWN = 5  # seconds