# handlers/games.py
import logging
from telegram import Update
from telegram.ext import ContextTypes
from db.database import Database
from services.game_engine import GameEngine
from services.price_fetcher import PriceFetcher
from utils.decorators import rate_limit
from config import Config

logger = logging.getLogger(__name__)

class GamesHandler:
    def __init__(self, db: Database, game_engine: GameEngine, price_fetcher: PriceFetcher):
        self.db = db
        self.game_engine = game_engine
        self.price_fetcher = price_fetcher
    
    @rate_limit(3)
    async def coinflip_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /coinflip command"""
        if len(context.args) != 1:
            await update.message.reply_text(
                "📖 Usage: /coinflip <amount>\n"
                f"Example: /coinflip 100\n\n"
                f"Min bet: ${Config.MIN_BET}, Max bet: ${Config.MAX_BET}"
            )
            return
        
        try:
            bet_amount = float(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ Invalid amount! Please enter a number.")
            return
        
        if bet_amount < Config.MIN_BET or bet_amount > Config.MAX_BET:
            await update.message.reply_text(f"❌ Bet must be between ${Config.MIN_BET} and ${Config.MAX_BET}")
            return
        
        user_id = update.effective_user.id
        
        # Ensure user exists
        user = await self.db.get_user(user_id)
        if not user:
            await self.db.create_user(user_id, update.effective_user.username)
        
        try:
            success, message, payout = await self.game_engine.dice_roll(user_id, bet_amount)
            await update.message.reply_text(message)
        except Exception as e:
            logger.error(f"Error in roll_command: {e}")
            await update.message.reply_text("❌ Error playing dice roll. Please try again.")
    
    @rate_limit(5)
    async def predict_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /predict command"""
        if len(context.args) != 3:
            await update.message.reply_text(
                "📖 Usage: /predict <CRYPTO> <up/down> <amount>\n"
                "Example: /predict BTC up 500\n\n"
                "🎯 Bet on price direction in next 10 minutes\n"
                "✅ Correct = 2x payout\n"
                "❌ Wrong = lose bet\n\n"
                "Supported: BTC, ETH, SOL, ADA, DOT, MATIC, LINK, UNI, DOGE, SHIB"
            )
            return
        
        symbol = context.args[0].upper()
        direction = context.args[1].lower()
        
        if direction not in ['up', 'down']:
            await update.message.reply_text("❌ Direction must be 'up' or 'down'")
            return
        
        try:
            bet_amount = float(context.args[2])
        except ValueError:
            await update.message.reply_text("❌ Invalid amount! Please enter a number.")
            return
        
        if bet_amount < Config.MIN_BET or bet_amount > Config.MAX_BET:
            await update.message.reply_text(f"❌ Bet must be between ${Config.MIN_BET} and ${Config.MAX_BET}")
            return
        
        user_id = update.effective_user.id
        
        # Ensure user exists
        user = await self.db.get_user(user_id)
        if not user:
            await self.db.create_user(user_id, update.effective_user.username)
        
        try:
            success, message, payout = await self.game_engine.coin_flip(user_id, bet_amount)
            await update.message.reply_text(message)
        except Exception as e:
            logger.error(f"Error in coinflip_command: {e}")
            await update.message.reply_text("❌ Error playing coin flip. Please try again.")

    @rate_limit(3)
    async def slots_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /slots command"""
        if len(context.args) != 1:
            await update.message.reply_text(
                "📖 Usage: /slots <amount>\n"
                f"Example: /slots 50\n\n"
                f"Min bet: ${Config.MIN_BET}, Max bet: ${Config.MAX_BET}\n\n"
                "💎💎💎 = x50 (JACKPOT!)\n"
                "🎰🎰🎰 = x25 (MEGA WIN!)\n"
                "3 of a kind = x10\n"
                "2 matching = x2"
            )
            return
        
        try:
            bet_amount = float(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ Invalid amount! Please enter a number.")
            return
        
        if bet_amount < Config.MIN_BET or bet_amount > Config.MAX_BET:
            await update.message.reply_text(f"❌ Bet must be between ${Config.MIN_BET} and ${Config.MAX_BET}")
            return
        
        user_id = update.effective_user.id
        
        # Ensure user exists
        user = await self.db.get_user(user_id)
        if not user:
            await self.db.create_user(user_id, update.effective_user.username)
        
        try:
            success, message, payout = await self.game_engine.slot_machine(user_id, bet_amount)
            await update.message.reply_text(message)
        except Exception as e:
            logger.error(f"Error in slots_command: {e}")
            await update.message.reply_text("❌ Error playing slots. Please try again.")
    
    @rate_limit(3)
    async def roll_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /roll command"""
        if len(context.args) != 1:
            await update.message.reply_text(
                "📖 Usage: /roll <amount>\n"
                f"Example: /roll 200\n\n"
                f"Min bet: ${Config.MIN_BET}, Max bet: ${Config.MAX_BET}\n\n"
                "🎲 Payouts:\n"
                "95-100: x5 (LEGENDARY!)\n"
                "80-94: x2 (WIN!)\n"
                "1-79: Lose 💀"
            )
            return
        
        try:
            bet_amount = float(context.args[0])
        except ValueError:
            await update.message.reply_text("❌ Invalid amount! Please enter a number.")
            return
        
        if bet_amount < Config.MIN_BET or bet_amount > Config.MAX_BET:
            await update.message.reply_text(f"❌ Bet must be between ${Config.MIN_BET} and ${Config.MAX_BET}")
            return
        
        user_id = update.effective_user.id
        success, message, payout = await self.game_engine.dice_roll(user_id, bet_amount)
        
        await update.message.reply_text(message)
    
    