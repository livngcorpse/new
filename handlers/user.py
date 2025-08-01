# handlers/user.py
import logging
from telegram import Update
from telegram.ext import ContextTypes
from db.database import Database
from services.portfolio_manager import PortfolioManager
from services.price_fetcher import PriceFetcher
from utils.decorators import rate_limit

logger = logging.getLogger(__name__)

class UserHandler:
    def __init__(self, db: Database, portfolio_manager: PortfolioManager, price_fetcher: PriceFetcher):
        self.db = db
        self.portfolio_manager = portfolio_manager
        self.price_fetcher = price_fetcher
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        try:
            user = update.effective_user
            
            # Create or get user
            db_user = await self.db.get_user(user.id)
            if not db_user:
                await self.db.create_user(user.id, user.username)
                message = f"""
🎉 Welcome to the Fake Crypto Trading World, {user.first_name}!

💰 Starting balance: $10,000 (fake money)
🎮 This is a simulation - no real money involved!

📚 Commands:
• /portfolio - View your holdings
• /prices - Current crypto prices  
• /buy <CRYPTO> <AMOUNT> - Buy crypto
• /sell <CRYPTO> - Sell all crypto
• /leaderboard - Top traders

🎲 Games:
• /coinflip <amount> - 50/50 chance to double
• /slots <amount> - Slot machine
• /roll <amount> - Dice roll (1-100)
• /predict <CRYPTO> <up/down> <amount> - 10min prediction

Remember: Losing money has never been this fun! 😄
                """
            else:
                message = f"""
👋 Welcome back, {user.first_name}!

💰 Current balance: ${float(db_user['balance']):,.2f}
📊 Use /portfolio to see your holdings
🎮 Ready to lose more fake money? Let's go!
                """
            
            await update.message.reply_text(message)
            
        except Exception as e:
            logger.error(f"Error in start_command: {e}")
            await update.message.reply_text("❌ Error starting bot. Please try again.")
    
    @rate_limit(2)
    async def portfolio_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /portfolio command"""
        try:
            user_id = update.effective_user.id
            user = await self.db.get_user(user_id)
            
            if not user:
                await update.message.reply_text("❌ Please start with /start first!")
                return
            
            total_value, portfolio_details = await self.portfolio_manager.calculate_portfolio_value(user_id)
            
            message = f"💼 **{update.effective_user.first_name}'s Portfolio**\n\n"
            message += f"💵 Cash: ${float(user['balance']):,.2f}\n"
            
            if portfolio_details:
                message += "\n📈 **Crypto Holdings:**\n"
                crypto_total = 0
                
                for symbol, details in portfolio_details.items():
                    change_emoji = "📈" if details['change_24h'] >= 0 else "📉"
                    message += f"{change_emoji} **{symbol}**: {details['amount']:.8f}\n"
                    message += f"   └ ${details['price']:,.2f} × {details['amount']:.8f} = ${details['value']:,.2f}\n"
                    message += f"   └ 24h: {details['change_24h']:+.2f}%\n"
                    crypto_total += details['value']
            else:
                message += "\n📈 **Crypto Holdings:** None\n"
                crypto_total = 0
            
            message += f"\n💎 **Total Portfolio Value:** ${total_value:,.2f}\n"
            message += f"📊 Cash: ${float(user['balance']):,.2f} | Crypto: ${crypto_total:,.2f}\n"
            message += f"🏆 Total Trades: {user.get('total_trades', 0)}"
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in portfolio_command: {e}")
            await update.message.reply_text("❌ Error fetching portfolio. Please try again later.")