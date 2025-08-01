# bot.py
import logging
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import Config
from db.database import Database
from services.price_fetcher import PriceFetcher
from services.portfolio_manager import PortfolioManager
from services.game_engine import GameEngine
from handlers.user import UserHandler
from handlers.trading import TradingHandler
from handlers.games import GamesHandler
from handlers.leaderboard import LeaderboardHandler

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class CryptoTradingBot:
    def __init__(self):
        self.db = Database()
        self.price_fetcher = PriceFetcher()
        self.portfolio_manager = None
        self.game_engine = None
        self.handlers = {}
        self.application = None
        
    async def initialize(self):
        """Initialize all services"""
        logger.info("Initializing bot services...")
        
        # Initialize database
        await self.db.connect()
        
        # Initialize price fetcher
        await self.price_fetcher.start()
        
        # Initialize managers
        self.portfolio_manager = PortfolioManager(self.db, self.price_fetcher)
        self.game_engine = GameEngine(self.db, self.price_fetcher)
        
        # Initialize handlers
        self.handlers = {
            'user': UserHandler(self.db, self.portfolio_manager, self.price_fetcher),
            'trading': TradingHandler(self.db, self.portfolio_manager, self.price_fetcher),
            'games': GamesHandler(self.db, self.game_engine, self.price_fetcher),
            'leaderboard': LeaderboardHandler(self.db, self.portfolio_manager)
        }
        
        logger.info("Bot services initialized successfully!")
    
    def setup_handlers(self):
        """Setup command handlers"""
        app = self.application
        
        # User commands
        app.add_handler(CommandHandler("start", self.handlers['user'].start_command))
        app.add_handler(CommandHandler("portfolio", self.handlers['user'].portfolio_command))
        
        # Trading commands
        app.add_handler(CommandHandler("buy", self.handlers['trading'].buy_command))
        app.add_handler(CommandHandler("sell", self.handlers['trading'].sell_command))
        app.add_handler(CommandHandler("prices", self.handlers['trading'].prices_command))
        
        # Game commands
        app.add_handler(CommandHandler("coinflip", self.handlers['games'].coinflip_command))
        app.add_handler(CommandHandler("slots", self.handlers['games'].slots_command))
        app.add_handler(CommandHandler("roll", self.handlers['games'].roll_command))
        app.add_handler(CommandHandler("predict", self.handlers['games'].predict_command))
        
        # Leaderboard
        app.add_handler(CommandHandler("leaderboard", self.handlers['leaderboard'].leaderboard_command))
        
        # Help command
        app.add_handler(CommandHandler("help", self.help_command))
        
        logger.info("Command handlers registered")
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🎮 **FAKE CRYPTO TRADING BOT** 🎮

📊 **Trading Commands:**
• /portfolio - View your holdings
• /prices - Current crypto prices  
• /buy <CRYPTO> <AMOUNT> - Buy crypto (e.g., /buy BTC 1000)
• /sell <CRYPTO> - Sell all holdings (e.g., /sell ETH)

🎲 **Game Commands:**
• /coinflip <amount> - 50/50 chance to double your bet
• /slots <amount> - Slot machine with big payouts
• /roll <amount> - Dice roll game (1-100)
• /predict <CRYPTO> <up/down> <amount> - Bet on price direction

🏆 **Other Commands:**
• /leaderboard - Top fake traders
• /help - Show this message

💰 **Supported Cryptos:**
BTC, ETH, SOL, ADA, DOT, MATIC, LINK, UNI, DOGE, SHIB

🎯 **Remember:** This is all fake money for entertainment!
Real prices, fake profits, real fun! 😄
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def prediction_checker(self):
        """Background task to check predictions"""
        while True:
            try:
                await self.game_engine.check_predictions()
                await asyncio.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"Error checking predictions: {e}")
                await asyncio.sleep(60)
    
    async def price_updater(self):
        """Background task to update prices"""
        while True:
            try:
                await self.price_fetcher.update_prices()
                await asyncio.sleep(15)  # Update every 15 seconds
            except Exception as e:
                logger.error(f"Error updating prices: {e}")
                await asyncio.sleep(30)
    
    async def run(self):
        """Run the bot"""
        logger.info("Starting Crypto Trading Bot...")
        
        # Initialize services
        await self.initialize()
        
        # Create application
        self.application = Application.builder().token(Config.BOT_TOKEN).build()
        
        # Setup handlers
        self.setup_handlers()
        
        # Start background tasks
        asyncio.create_task(self.prediction_checker())
        asyncio.create_task(self.price_updater())
        
        # Start the bot
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Bot is running! Press Ctrl+C to stop.")
        
        try:
            # Keep the bot running
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Shutting down bot...")
        finally:
            await self.cleanup()
    
    async def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up resources...")
        
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
        
        if self.price_fetcher:
            await self.price_fetcher.stop()
        
        if self.db and self.db.pool:
            await self.db.pool.close()
        
        logger.info("Cleanup completed")

def main():
    """Main entry point"""
    if not Config.BOT_TOKEN:
        logger.error("BOT_TOKEN not found in environment variables!")
        return
    
    bot = CryptoTradingBot()
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")

if __name__ == "__main__":
    main()