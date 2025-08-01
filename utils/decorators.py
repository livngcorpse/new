# utils/decorators.py
import time
import functools
from typing import Dict, Callable
from config import Config

# Simple in-memory rate limiting
user_cooldowns: Dict[int, Dict[str, float]] = {}

def rate_limit(cooldown_seconds: int = Config.COMMAND_COOLDOWN):
    """Rate limiting decorator"""
    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(update, context, *args, **kwargs):
            user_id = update.effective_user.id
            command_name = func.__name__
            current_time = time.time()
            
            if user_id not in user_cooldowns:
                user_cooldowns[user_id] = {}
            
            last_used = user_cooldowns[user_id].get(command_name, 0)
            time_diff = current_time - last_used
            
            if time_diff < cooldown_seconds:
                remaining = cooldown_seconds - time_diff
                await update.message.reply_text(
                    f"⏰ Slow down! Wait {remaining:.1f} seconds before using this command again."
                )
                return
            
            user_cooldowns[user_id][command_name] = current_time
            return await func(update, context, *args, **kwargs)
        
        return wrapper
    return decorator

def admin_required(func: Callable):
    """Admin only decorator"""
    @functools.wraps(func)
    async def wrapper(update, context, *args, **kwargs):
        user_id = update.effective_user.id
        # Add your admin user IDs here
        admin_ids = []  # Replace with actual admin IDs
        
        if user_id not in admin_ids:
            await update.message.reply_text("🚫 Admin access required!")
            return
            
        return await func(update, context, *args, **kwargs)
    
    return wrapper