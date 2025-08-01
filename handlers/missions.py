# 1. Daily Missions System (handlers/missions.py)
import logging
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import ContextTypes
from db.database import Database
from utils.decorators import rate_limit

class MissionsHandler:
    def __init__(self, db: Database):
        self.db = db
        self.daily_missions = [
            {"type": "trades", "target": 3, "reward": 500, "description": "Make 3 trades today"},
            {"type": "double_portfolio", "target": 1, "reward": 1000, "description": "Double your portfolio in 24h"},
            {"type": "coinflip_wins", "target": 3, "reward": 300, "description": "Win 3 coin flips in a row"},
            {"type": "slots_jackpot", "target": 1, "reward": 2000, "description": "Hit a slots jackpot"},
            {"type": "prediction_wins", "target": 2, "reward": 800, "description": "Win 2 price predictions"},
        ]
    
    async def create_daily_missions(self, user_id: int):
        """Create daily missions for user"""
        async with self.db.pool.acquire() as conn:
            # Check if user already has missions for today
            existing = await conn.fetchval(
                "SELECT COUNT(*) FROM missions WHERE user_id = $1 AND date = CURRENT_DATE",
                user_id
            )
            
            if existing > 0:
                return
            
            # Create 2 random missions for the day
            import random
            selected_missions = random.sample(self.daily_missions, 2)
            
            for mission in selected_missions:
                await conn.execute('''
                    INSERT INTO missions (user_id, mission_type, progress, target, reward, date)
                    VALUES ($1, $2, 0, $3, $4, CURRENT_DATE)
                ''', user_id, mission['type'], mission['target'], mission['reward'])
    
    @rate_limit(5)
    async def missions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /missions command"""
        user_id = update.effective_user.id
        
        # Create missions if they don't exist
        await self.create_daily_missions(user_id)
        
        # Get today's missions
        async with self.db.pool.acquire() as conn:
            missions = await conn.fetch('''
                SELECT * FROM missions 
                WHERE user_id = $1 AND date = CURRENT_DATE
                ORDER BY completed ASC, id ASC
            ''', user_id)
        
        if not missions:
            await update.message.reply_text("🎯 No missions available today! Check back tomorrow.")
            return
        
        message = "🎯 **TODAY'S MISSIONS** 🎯\n\n"
        
        for mission in missions:
            status = "✅" if mission['completed'] else "🎯"
            progress_bar = "█" * min(10, int((mission['progress'] / mission['target']) * 10))
            progress_bar += "░" * (10 - len(progress_bar))
            
            # Get mission description
            mission_desc = next(
                (m['description'] for m in self.daily_missions if m['type'] == mission['mission_type']),
                mission['mission_type']
            )
            
            message += f"{status} **{mission_desc}**\n"
            message += f"   📊 Progress: [{progress_bar}] {mission['progress']}/{mission['target']}\n"
            message += f"   💰 Reward: ${mission['reward']:,.2f}\n\n"
        
        message += "💡 *Complete missions to earn bonus fake money!*"
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def update_mission_progress(self, user_id: int, mission_type: str, increment: int = 1):
        """Update mission progress and check completion"""
        async with self.db.pool.acquire() as conn:
            # Update progress
            await conn.execute('''
                UPDATE missions 
                SET progress = progress + $1 
                WHERE user_id = $2 AND mission_type = $3 AND date = CURRENT_DATE AND completed = FALSE
            ''', increment, user_id, mission_type)
            
            # Check for completion
            completed = await conn.fetch('''
                UPDATE missions 
                SET completed = TRUE 
                WHERE user_id = $1 AND mission_type = $2 AND date = CURRENT_DATE 
                  AND progress >= target AND completed = FALSE
                RETURNING reward
            ''', user_id, mission_type)
            
            # Award rewards
            for mission in completed:
                reward = float(mission['reward'])
                await conn.execute(
                    "UPDATE users SET balance = balance + $1 WHERE user_id = $2",
                    reward, user_id
                )
                return reward
        return 0