from typing import Tuple, Optional
from datetime import datetime, timedelta
from db.database import Database

class EventsManager:
    def __init__(self, db: Database):
        self.db = db
        self.weekly_events = [
            {
                "name": "Rags to Riches",
                "description": "Start with $1000, make it $10k in 7 days",
                "starting_balance": 1000,
                "target": 10000,
                "duration_days": 7,
                "rewards": [5000, 3000, 1000]  # Top 3 rewards
            },
            {
                "name": "Diamond Hands Challenge",
                "description": "Hold crypto for 7 days without selling",
                "starting_balance": 5000,
                "target": 1,  # Just need to hold
                "duration_days": 7,
                "rewards": [2000, 1500, 500]
            }
        ]
    
    async def create_weekly_event(self, event_type: str):
        """Create a new weekly event"""
        event = next((e for e in self.weekly_events if e['name'].lower().replace(' ', '_') == event_type), None)
        if not event:
            return False
        
        start_date = datetime.now()
        end_date = start_date + timedelta(days=event['duration_days'])
        
        async with self.db.pool.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS weekly_events (
                    id SERIAL PRIMARY KEY,
                    event_name VARCHAR(100) NOT NULL,
                    start_date TIMESTAMP NOT NULL,
                    end_date TIMESTAMP NOT NULL,
                    event_data JSONB NOT NULL,
                    active BOOLEAN DEFAULT TRUE
                )
            ''')
            
            await conn.execute('''
                INSERT INTO weekly_events (event_name, start_date, end_date, event_data)
                VALUES ($1, $2, $3, $4)
            ''', event['name'], start_date, end_date, event)
        
        return True