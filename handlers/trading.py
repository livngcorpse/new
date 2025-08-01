# handlers/trading.py
import logging
from telegram import Update
from telegram.ext import ContextTypes
from db.database import Database
from services.portfolio_manager import PortfolioManager
from services.price_fetcher import PriceFetcher
from utils.decorators import rate_limit
from config import Config

logger = logging.getLogger(__name__)

class TradingHandler:
    def __init__(self, db: Database, portfolio_manager: PortfolioManager, price_fetcher: PriceFetcher):
        self.db = db
        self.portfolio_manager = portfolio_manager
        self.price_fetcher = price_fetcher
    
    @rate_limit(Config.TRADE_COOLDOWN)
    async def buy_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /buy command"""
        if len(context.args) != 2:
            await update.message.reply_text(
                "📖 Usage: /buy <CRYPTO> <AMOUNT>\n"
                "Example: /buy BTC 1000\n\n"
                "Supported coins: BTC, ETH, SOL, ADA, DOT, MATIC, LINK, UNI, DOGE, SHIB"
            )
            return
        
        symbol = context.args[0].upper()
        try:
            amount = float(context.args[1])
        except ValueError:
            await update.message.reply_text("❌ Invalid amount! Please enter a number.")
            return
        
        if amount < 10:
            await update.message.reply_text("❌ Minimum purchase: $10")
            return
        
        if not self.price_fetcher.is_supported(symbol):
            await update.message.reply_text(f"❌ {symbol} is not supported!")
            return
        
        user_id = update.effective_user.id
        
        # Ensure user exists
        user = await self.db.get_user(user_id)
        if not user:
            await self.db.create_user(user_id, update.effective_user.username)
        
        success, message = await self.portfolio_manager.buy_crypto(user_id, symbol, amount)
        
        if success:
            # Success response with some personality
            responses = [
                f"🚀 {message}\n\nTo the moon or to the floor? Place your bets!",
                f"💎 {message}\n\nWelcome to the {symbol} holders club!",
                f"⚡ {message}\n\nYou're either a genius or about to learn an expensive lesson.",
                f"🎯 {message}\n\nRemember: buy high, sell low. Wait, that's not right...",
            ]
            response_text = responses[hash(str(user_id)) % len(responses)]
            await update.message.reply_text(response_text)
        else:
            await update.message.reply_text(f"❌ {message}")
    
    @rate_limit(Config.TRADE_COOLDOWN)
    async def sell_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /sell command"""
        if len(context.args) != 1:
            await update.message.reply_text(
                "📖 Usage: /sell <CRYPTO>\n"
                "Example: /sell BTC\n\n"
                "This will sell ALL your holdings of that crypto."
            )
            return
        
        symbol = context.args[0].upper()
        
        if not self.price_fetcher.is_supported(symbol):
            await update.message.reply_text(f"❌ {symbol} is not supported!")
            return
        
        user_id = update.effective_user.id
        
        # Ensure user exists
        user = await self.db.get_user(user_id)
        if not user:
            await update.message.reply_text("❌ Please start with /start first!")
            return
        
        success, message = await self.portfolio_manager.sell_crypto(user_id, symbol)
        
        if success:
            # Add some personality
            responses = [
                f"💸 {message}",
                f"📉 {message}\n\n*Paper hands detected! Hope you didn't sell the bottom...* 🧻",
                f"💰 {message}\n\n*Sometimes the best trade is the one you close. Or not.* 🤷‍♂️",
                f"🔄 {message}\n\n*Sold! Now you can watch it pump 200% tomorrow.* 📈"
            ]
            response_text = responses[hash(str(user_id)) % len(responses)]
            await update.message.reply_text(response_text)
        else:
            await update.message.reply_text(f"❌ {message}")
    
    @rate_limit(3)
    async def prices_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /prices command"""
        try:
            all_prices = await self.price_fetcher.get_all_prices()
            
            if not all_prices:
                await update.message.reply_text("❌ Price data temporarily unavailable. Try again in a moment!")
                return
            
            message = "💹 **Current Crypto Prices**\n\n"
            
            for symbol, data in sorted(all_prices.items()):
                change_emoji = "📈" if data['change_24h'] >= 0 else "📉"
                change_color = "🟢" if data['change_24h'] >= 0 else "🔴"
                
                message += f"{change_emoji} **{symbol}**: ${data['price']:,.2f}\n"
                message += f"   └ 24h: {change_color} {data['change_24h']:+.2f}%\n"
            
            message += f"\n🕐 Last updated: Just now\n"
            message += f"💡 Use /buy <CRYPTO> <AMOUNT> to trade!"
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in prices_command: {e}")
            await update.message.reply_text("❌ Error fetching prices. Please try again later.")