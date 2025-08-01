# services/portfolio_manager.py
import logging
from typing import Dict, Tuple, Optional
from db.database import Database
from services.price_fetcher import PriceFetcher

logger = logging.getLogger(__name__)

class PortfolioManager:
    def __init__(self, db: Database, price_fetcher: PriceFetcher):
        self.db = db
        self.price_fetcher = price_fetcher
    
    async def calculate_portfolio_value(self, user_id: int) -> Tuple[float, Dict]:
        """Calculate total portfolio value with current prices"""
        user = await self.db.get_user(user_id)
        if not user:
            return 0.0, {}
        
        portfolio = user.get('portfolio', {})
        total_crypto_value = 0.0
        portfolio_details = {}
        
        for symbol, amount in portfolio.items():
            if amount > 0:
                price_data = await self.price_fetcher.get_price(symbol)
                if price_data:
                    current_value = amount * price_data['price']
                    total_crypto_value += current_value
                    portfolio_details[symbol] = {
                        'amount': amount,
                        'price': price_data['price'],
                        'value': current_value,
                        'change_24h': price_data.get('change_24h', 0)
                    }
        
        total_value = float(user['balance']) + total_crypto_value
        return total_value, portfolio_details
    
    async def buy_crypto(self, user_id: int, symbol: str, usd_amount: float) -> Tuple[bool, str]:
        """Buy cryptocurrency with USD"""
        user = await self.db.get_user(user_id)
        if not user:
            return False, "User not found"
        
        if float(user['balance']) < usd_amount:
            return False, "💸 Insufficient balance! You're broker than you thought."
        
        price_data = await self.price_fetcher.get_price(symbol)
        if not price_data:
            return False, f"❌ Price data not available for {symbol}"
        
        crypto_amount = usd_amount / price_data['price']
        
        # Update portfolio
        portfolio = user.get('portfolio', {})
        portfolio[symbol] = portfolio.get(symbol, 0) + crypto_amount
        
        # Update balance
        new_balance = float(user['balance']) - usd_amount
        
        # Save to database
        await self.db.update_balance(user_id, new_balance)
        await self.db.update_portfolio(user_id, portfolio)
        await self.db.log_trade(user_id, 'BUY', symbol, crypto_amount, price_data['price'], usd_amount)
        
        return True, f"✅ Bought {crypto_amount:.8f} {symbol} for ${usd_amount:,.2f}\n💰 New balance: ${new_balance:,.2f}"
    
    async def sell_crypto(self, user_id: int, symbol: str, amount: Optional[float] = None) -> Tuple[bool, str]:
        """Sell cryptocurrency for USD"""
        user = await self.db.get_user(user_id)
        if not user:
            return False, "User not found"
        
        portfolio = user.get('portfolio', {})
        current_amount = portfolio.get(symbol, 0)
        
        if current_amount <= 0:
            return False, f"❌ You don't own any {symbol}. Can't sell what you don't have!"
        
        # If no amount specified, sell all
        if amount is None:
            amount = current_amount
        
        if amount > current_amount:
            return False, f"❌ You only have {current_amount:.8f} {symbol}"
        
        price_data = await self.price_fetcher.get_price(symbol)
        if not price_data:
            return False, f"❌ Price data not available for {symbol}"
        
        usd_value = amount * price_data['price']
        
        # Update portfolio
        portfolio[symbol] = current_amount - amount
        if portfolio[symbol] <= 0:
            del portfolio[symbol]
        
        # Update balance
        new_balance = float(user['balance']) + usd_value
        
        # Save to database
        await self.db.update_balance(user_id, new_balance)
        await self.db.update_portfolio(user_id, portfolio)
        await self.db.log_trade(user_id, 'SELL', symbol, amount, price_data['price'], usd_value)
        
        return True, f"✅ Sold {amount:.8f} {symbol} for ${usd_value:,.2f}\n💰 New balance: ${new_balance:,.2f}"