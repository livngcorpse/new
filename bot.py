import logging
import asyncio
from typing import Optional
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
        self.db: Optional[Database] = None
        self.price_fetcher: Optional[PriceFetcher] = None
        self.portfolio_manager: Optional[PortfolioManager] = None
        self.game_engine: Optional[GameEngine] = None

        # Direct handler references
        self.user_handler: Optional[UserHandler] = None
        self.trading_handler: Optional[TradingHandler] = None
        self.games_handler: Optional[GamesHandler] = None
        self.leaderboard_handler: Optional[LeaderboardHandler] = None

        self.application: Optional[Application] = None

    async def initialize(self):
        """Initialize all services"""
        logger.info("Initializing bot services...")

        # Initialize database
        self.db = Database()
        await self.db.connect()

        # Initialize price fetcher
        self.price_fetcher = PriceFetcher()
        await self.price_fetcher.start()

        # Initialize managers
        self.portfolio_manager = PortfolioManager(self.db, self.price_fetcher)
        self.game_engine = GameEngine(self.db, self.price_fetcher)

        # Initialize handlers
        self.user_handler = UserHandler(self.db, self.portfolio_manager, self.price_fetcher)
        self.trading_handler = TradingHandler(self.db, self.portfolio_manager, self.price_fetcher)
        self.games_handler = GamesHandler(self.db, self.game_engine, self.price_fetcher)
        self.leaderboard_handler = LeaderboardHandler(self.db, self.portfolio_manager)

        logger.info("Bot services initialized successfully!")

    def setup_handlers(self):
        """Setup command handlers"""
        app = self.application

        # User commands - Fixed: Pass self to access handler methods
        app.add_handler(CommandHandler("start", self.user_handler.start_command))
        app.add_handler(CommandHandler("portfolio", self.user_handler.portfolio_command))

        # Trading commands
        app.add_handler(CommandHandler("buy", self.trading_handler.buy_command))
        app.add_handler(CommandHandler("sell", self.trading_handler.sell_command))
        app.add_handler(CommandHandler("prices", self.trading_handler.prices_command))

        # Game commands
        app.add_handler(CommandHandler("coinflip", self.games_handler.coinflip_command))
        app.add_handler(CommandHandler("slots", self.games_handler.slots_command))
        app.add_handler(CommandHandler("roll", self.games_handler.roll_command))
        app.add_handler(CommandHandler("predict", self.games_handler.predict_command))

        # Leaderboard
        app.add_handler(CommandHandler("leaderboard", self.leaderboard_handler.leaderboard_command))

        # Help command - Fixed: Use lambda to bind self
        app.add_handler(CommandHandler("help", lambda update, context: self.help_command(update, context)))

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
                await asyncio.sleep(60)
            except Exception as e:
                logger.error(f"Error checking predictions: {e}")
                await asyncio.sleep(60)

    async def price_updater(self):
        """Background task to update prices"""
        while True:
            try:
                await self.price_fetcher.update_prices()
                await asyncio.sleep(15)
            except Exception as e:
                logger.error(f"Error updating prices: {e}")
                await asyncio.sleep(30)

    async def run(self):
        """Run the bot"""
        logger.info("Starting Crypto Trading Bot...")

        # Create application first
        self.application = Application.builder().token(Config.BOT_TOKEN).build()

        # Initialize services after app is created
        await self.initialize()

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
            # Use asyncio.Event().wait() instead of infinite loop
            stop_event = asyncio.Event()
            await stop_event.wait()
        except KeyboardInterrupt:
            logger.info("Shutting down bot...")
        finally:
            await self.cleanup()

    async def cleanup(self):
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