# handlers/leaderboard.py
import logging
from telegram import Update
from datetime import datetime
from telegram.ext import ContextTypes
from db.database import Database
from services.portfolio_manager import PortfolioManager
from utils.decorators import rate_limit

logger = logging.getLogger(__name__)

class LeaderboardHandler:
    def __init__(self, db: Database, portfolio_manager):
        self.db = db
        self.portfolio_manager = portfolio_manager
    
    @rate_limit(5)
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show detailed user statistics"""
        user_id = update.effective_user.id
        
        async with self.db.pool.acquire() as conn:
            # Get user stats
            user_stats = await conn.fetchrow('''
                SELECT 
                    u.username, u.balance, u.total_trades, u.created_at,
                    COUNT(DISTINCT t.crypto) as unique_cryptos,
                    SUM(CASE WHEN g.result IN ('WIN', 'JACKPOT', 'MEGA WIN', 'BIG WIN', 'LEGENDARY') THEN 1 ELSE 0 END) as games_won,
                    COUNT(g.id) as total_games,
                    MAX(g.payout) as biggest_win
                FROM users u
                LEFT JOIN trades t ON u.user_id = t.user_id
                LEFT JOIN game_logs g ON u.user_id = g.user_id
                WHERE u.user_id = $1
                GROUP BY u.user_id, u.username, u.balance, u.total_trades, u.created_at
            ''', user_id)
            
            if not user_stats:
                await update.message.reply_text("❌ User not found!")
                return
        
        # Calculate portfolio value
        total_value, portfolio_details = await self.portfolio_manager.calculate_portfolio_value(user_id)
        
        # Calculate win rate
        win_rate = (user_stats['games_won'] / max(user_stats['total_games'], 1)) * 100
        
        message = f"📊 **{user_stats['username'] or 'Anonymous'}'s Stats** 📊\n\n"
        message += f"💰 **Net Worth:** ${total_value:,.2f}\n"
        message += f"💵 **Cash:** ${float(user_stats['balance']):,.2f}\n"
        message += f"📈 **Total Trades:** {user_stats['total_trades']}\n"
        message += f"🔀 **Unique Cryptos Traded:** {user_stats['unique_cryptos'] or 0}\n\n"
        
        message += f"🎲 **Gaming Stats:**\n"
        message += f"   🎯 Games Played: {user_stats['total_games']}\n"
        message += f"   🏆 Games Won: {user_stats['games_won']}\n"
        message += f"   📊 Win Rate: {win_rate:.1f}%\n"
        message += f"   💎 Biggest Win: ${float(user_stats['biggest_win'] or 0):,.2f}\n\n"
        
        # Portfolio diversity
        if portfolio_details:
            message += f"📈 **Portfolio Diversity:** {len(portfolio_details)} coins\n"
            for symbol, details in list(portfolio_details.items())[:3]:  # Top 3 holdings
                percentage = (details['value'] / total_value) * 100
                message += f"   • {symbol}: {percentage:.1f}% (${details['value']:,.2f})\n"
        
        days_active = (datetime.now() - user_stats['created_at']).days
        message += f"\n⏰ **Account Age:** {days_active} days"
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    @rate_limit(5)
    async def leaderboard_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show top 10 users ranked by net worth (balance + portfolio)"""
        async with self.db.pool.acquire() as conn:
            # Get top 10 users ranked by total net worth
            rows = await conn.fetch('''
                SELECT 
                    u.username,
                    u.balance,
                    COALESCE(SUM(p.quantity * p.price_usd), 0) AS portfolio_value,
                    (u.balance + COALESCE(SUM(p.quantity * p.price_usd), 0)) AS net_worth
                FROM users u
                LEFT JOIN portfolios p ON u.user_id = p.user_id
                GROUP BY u.user_id
                ORDER BY net_worth DESC
                LIMIT 10;
            ''')

        if not rows:
            await update.message.reply_text("❌ Leaderboard is empty!")
            return

        message = "🏆 *Top 10 Crypto Traders* 🏆\n\n"
        for i, row in enumerate(rows, 1):
            username = row["username"] or f"User#{i}"
            net_worth = float(row["net_worth"] or 0)
            message += f"{i}. {username} — ${net_worth:,.2f}\n"

        await update.message.reply_text(message, parse_mode="Markdown")
