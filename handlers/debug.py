import time  # Add this line
from typing import Tuple, Optional
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import ContextTypes
from db.database import Database
from utils.decorators import admin_required

class DebugHandler:
    def __init__(self, db: Database, price_fetcher):
        self.db = db
        self.price_fetcher = price_fetcher
    
    @admin_required
    async def setbalance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Debug: Set user balance"""
        if len(context.args) != 2:
            await update.message.reply_text("Usage: /setbalance <user_id> <amount>")
            return
        
        try:
            user_id = int(context.args[0])
            amount = float(context.args[1])
            await self.db.update_balance(user_id, amount)
            await update.message.reply_text(f"✅ Set balance for {user_id} to ${amount:,.2f}")
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {e}")
    
    @admin_required
    async def mockprice_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Debug: Mock crypto price"""
        if len(context.args) != 2:
            await update.message.reply_text("Usage: /mockprice <CRYPTO> <price>")
            return
        
        symbol = context.args[0].upper()
        try:
            price = float(context.args[1])
            # Override price in cache
            self.price_fetcher.price_cache[symbol] = {
                'price': price,
                'change_24h': 0,
                'timestamp': time.time()
            }
            await update.message.reply_text(f"✅ Mocked {symbol} price to ${price:,.2f}")
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {e}")