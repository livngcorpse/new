# db/database.py
import asyncpg
import asyncio
import logging
from typing import Optional, Dict, Any
from config import Config

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """Initialize database connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                Config.DATABASE_URL,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            await self.create_tables()
            logger.info("Database connected successfully")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    async def create_tables(self):
        """Create all necessary tables"""
        async with self.pool.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username VARCHAR(255),
                    balance DECIMAL(15,2) DEFAULT 10000.00,
                    portfolio JSONB DEFAULT '{}',
                    total_trades INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT REFERENCES users(user_id),
                    action VARCHAR(10) NOT NULL,
                    crypto VARCHAR(20) NOT NULL,
                    amount DECIMAL(15,8) NOT NULL,
                    price DECIMAL(15,2) NOT NULL,
                    total_value DECIMAL(15,2) NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT REFERENCES users(user_id),
                    crypto VARCHAR(20) NOT NULL,
                    direction VARCHAR(10) NOT NULL,
                    bet_amount DECIMAL(15,2) NOT NULL,
                    initial_price DECIMAL(15,2) NOT NULL,
                    target_time TIMESTAMP NOT NULL,
                    is_active BOOLEAN DEFAULT TRUE,
                    result VARCHAR(10),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS game_logs (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT REFERENCES users(user_id),
                    game_type VARCHAR(50) NOT NULL,
                    bet_amount DECIMAL(15,2) NOT NULL,
                    result VARCHAR(20) NOT NULL,
                    payout DECIMAL(15,2) DEFAULT 0,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS missions (
                    id SERIAL PRIMARY KEY,
                    user_id BIGINT REFERENCES users(user_id),
                    mission_type VARCHAR(100) NOT NULL,
                    progress INTEGER DEFAULT 0,
                    target INTEGER NOT NULL,
                    reward DECIMAL(15,2) NOT NULL,
                    completed BOOLEAN DEFAULT FALSE,
                    date DATE DEFAULT CURRENT_DATE
                )
            ''')
    
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user data"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM users WHERE user_id = $1", user_id
            )
            return dict(row) if row else None
    
    async def create_user(self, user_id: int, username: str = None) -> Dict[str, Any]:
        """Create new user"""
        async with self.pool.acquire() as conn:
            await conn.execute('''
                INSERT INTO users (user_id, username, balance, portfolio)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (user_id) DO NOTHING
            ''', user_id, username, Config.STARTING_BALANCE, {})
            
            return await self.get_user(user_id)
    
    async def update_balance(self, user_id: int, new_balance: float):
        """Update user balance"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET balance = $1, last_active = CURRENT_TIMESTAMP WHERE user_id = $2",
                new_balance, user_id
            )
    
    async def update_portfolio(self, user_id: int, portfolio: dict):
        """Update user portfolio"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET portfolio = $1, last_active = CURRENT_TIMESTAMP WHERE user_id = $2",
                portfolio, user_id
            )
    
    async def log_trade(self, user_id: int, action: str, crypto: str, amount: float, price: float, total_value: float):
        """Log trade transaction"""
        async with self.pool.acquire() as conn:
            await conn.execute('''
                INSERT INTO trades (user_id, action, crypto, amount, price, total_value)
                VALUES ($1, $2, $3, $4, $5, $6)
            ''', user_id, action, crypto, amount, price, total_value)
            
            # Update total trades count
            await conn.execute(
                "UPDATE users SET total_trades = total_trades + 1 WHERE user_id = $1",
                user_id
            )
    
    async def log_game(self, user_id: int, game_type: str, bet_amount: float, result: str, payout: float = 0):
        """Log game result"""
        async with self.pool.acquire() as conn:
            await conn.execute('''
                INSERT INTO game_logs (user_id, game_type, bet_amount, result, payout)
                VALUES ($1, $2, $3, $4, $5)
            ''', user_id, game_type, bet_amount, result, payout)
    
    async def get_leaderboard(self, limit: int = 10) -> list:
        """Get top users by portfolio value"""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch('''
                SELECT user_id, username, balance, portfolio, total_trades,
                       (balance + COALESCE((portfolio->>'total_value')::DECIMAL, 0)) as net_worth
                FROM users 
                ORDER BY net_worth DESC 
                LIMIT $1
            ''', limit)
            return [dict(row) for row in rows]