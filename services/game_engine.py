# services/game_engine.py
import random
import asyncio
import logging
from typing import Tuple, Optional
from datetime import datetime, timedelta
from db.database import Database
from services.price_fetcher import PriceFetcher

logger = logging.getLogger(__name__)

class GameEngine:
    def __init__(self, db: Database, price_fetcher: PriceFetcher):
        self.db = db
        self.price_fetcher = price_fetcher
        
        # Game settings
        self.slot_symbols = ['🍎', '🍋', '🍊', '🍇', '🍒', '💎', '🎰']
        self.slot_weights = [20, 20, 20, 15, 15, 5, 5]  # Rarity weights
    
    async def coin_flip(self, user_id: int, bet_amount: float) -> Tuple[bool, str, float]:
        """Play coin flip game"""
        user = await self.db.get_user(user_id)
        if not user or float(user['balance']) < bet_amount:
            return False, "💸 Insufficient balance!", 0
        
        # Flip coin
        result = random.choice(['HEADS', 'TAILS'])
        win = random.random() < 0.5  # 50% chance
        
        if win:
            payout = bet_amount * 2
            new_balance = float(user['balance']) - bet_amount + payout
            await self.db.update_balance(user_id, new_balance)
            await self.db.log_game(user_id, 'COINFLIP', bet_amount, 'WIN', payout)
            
            return True, f"🪙 Flipping... It's {result}! You WIN!\n💰 Won: ${payout:,.2f}\n💳 Balance: ${new_balance:,.2f}", payout
        else:
            new_balance = float(user['balance']) - bet_amount
            await self.db.update_balance(user_id, new_balance)
            await self.db.log_game(user_id, 'COINFLIP', bet_amount, 'LOSE', 0)
            
            return False, f"🪙 Flipping... It's {result}! You LOSE!\n💸 Lost: ${bet_amount:,.2f}\n💳 Balance: ${new_balance:,.2f}", 0
    
    async def slot_machine(self, user_id: int, bet_amount: float) -> Tuple[bool, str, float]:
        """Play slot machine game"""
        user = await self.db.get_user(user_id)
        if not user or float(user['balance']) < bet_amount:
            return False, "💸 Insufficient balance!", 0
        
        # Generate slot results
        symbols = random.choices(self.slot_symbols, weights=self.slot_weights, k=3)
        
        # Calculate payout
        payout = 0
        result_text = "LOSE"
        
        if symbols[0] == symbols[1] == symbols[2]:  # Three of a kind
            if symbols[0] == '💎':
                payout = bet_amount * 50  # Jackpot!
                result_text = "JACKPOT"
            elif symbols[0] == '🎰':
                payout = bet_amount * 25
                result_text = "MEGA WIN"
            else:
                payout = bet_amount * 10
                result_text = "BIG WIN"
        elif symbols[0] == symbols[1] or symbols[1] == symbols[2] or symbols[0] == symbols[2]:  # Two matching
            payout = bet_amount * 2
            result_text = "WIN"
        
        # Update balance
        net_result = payout - bet_amount
        new_balance = float(user['balance']) + net_result
        await self.db.update_balance(user_id, new_balance)
        await self.db.log_game(user_id, 'SLOTS', bet_amount, result_text, payout)
        
        slot_display = f"🎰 [ {symbols[0]} | {symbols[1]} | {symbols[2]} ] 🎰"
        
        if payout > 0:
            return True, f"{slot_display}\n🎉 {result_text}!\n💰 Won: ${payout:,.2f}\n💳 Balance: ${new_balance:,.2f}", payout
        else:
            return False, f"{slot_display}\n💀 You lose!\n💸 Lost: ${bet_amount:,.2f}\n💳 Balance: ${new_balance:,.2f}", 0
    
    async def dice_roll(self, user_id: int, bet_amount: float) -> Tuple[bool, str, float]:
        """Play dice roll game"""
        user = await self.db.get_user(user_id)
        if not user or float(user['balance']) < bet_amount:
            return False, "💸 Insufficient balance!", 0
        
        # Roll dice
        roll = random.randint(1, 100)
        
        # Calculate payout based on roll
        payout = 0
        if roll >= 95:  # 95-100
            payout = bet_amount * 5
            result_text = "LEGENDARY"
        elif roll >= 80:  # 80-94
            payout = bet_amount * 2
            result_text = "WIN"
        else:  # 1-79
            result_text = "LOSE"
        
        # Update balance
        net_result = payout - bet_amount
        new_balance = float(user['balance']) + net_result
        await self.db.update_balance(user_id, new_balance)
        await self.db.log_game(user_id, 'DICE', bet_amount, result_text, payout)
        
        if payout > 0:
            return True, f"🎲 You rolled: {roll}\n🎉 {result_text}!\n💰 Won: ${payout:,.2f}\n💳 Balance: ${new_balance:,.2f}", payout
        else:
            return False, f"🎲 You rolled: {roll}\n💀 Better luck next time!\n💸 Lost: ${bet_amount:,.2f}\n💳 Balance: ${new_balance:,.2f}", 0
    
    async def create_prediction(self, user_id: int, symbol: str, direction: str, bet_amount: float) -> Tuple[bool, str]:
        """Create price prediction bet"""
        user = await self.db.get_user(user_id)
        if not user or float(user['balance']) < bet_amount:
            return False, "💸 Insufficient balance!"
        
        price_data = await self.price_fetcher.get_price(symbol)
        if not price_data:
            return False, f"❌ Price data not available for {symbol}"
        
        # Deduct bet amount
        new_balance = float(user['balance']) - bet_amount
        await self.db.update_balance(user_id, new_balance)
        
        # Create prediction
        target_time = datetime.now() + timedelta(minutes=10)
        async with self.db.pool.acquire() as conn:
            prediction_id = await conn.fetchval('''
                INSERT INTO predictions (user_id, crypto, direction, bet_amount, initial_price, target_time)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
            ''', user_id, symbol, direction, bet_amount, price_data['price'], target_time)
        
        return True, f"🎯 Prediction placed!\n📊 {symbol}: ${price_data['price']:,.2f}\n📈 Direction: {direction.upper()}\n💰 Bet: ${bet_amount:,.2f}\n⏰ Results in 10 minutes!"
    
    async def check_predictions(self):
        """Check and resolve active predictions"""
        async with self.db.pool.acquire() as conn:
            predictions = await conn.fetch('''
                SELECT * FROM predictions 
                WHERE is_active = TRUE AND target_time <= CURRENT_TIMESTAMP
            ''')
            
            for prediction in predictions:
                await self._resolve_prediction(dict(prediction))
    
    async def _resolve_prediction(self, prediction: dict):
        """Resolve a single prediction"""
        price_data = await self.price_fetcher.get_price(prediction['crypto'])
        if not price_data:
            return
        
        initial_price = float(prediction['initial_price'])
        current_price = price_data['price']
        direction = prediction['direction']
        bet_amount = float(prediction['bet_amount'])
        
        # Determine if prediction was correct
        is_correct = False
        if direction == 'up' and current_price > initial_price:
            is_correct = True
        elif direction == 'down' and current_price < initial_price:
            is_correct = True
        
        # Calculate payout
        payout = bet_amount * 2 if is_correct else 0
        result = 'WIN' if is_correct else 'LOSE'
        
        # Update user balance if won
        if payout > 0:
            user = await self.db.get_user(prediction['user_id'])
            if user:
                new_balance = float(user['balance']) + payout
                await self.db.update_balance(prediction['user_id'], new_balance)
        
        # Mark prediction as resolved
        async with self.db.pool.acquire() as conn:
            await conn.execute('''
                UPDATE predictions 
                SET is_active = FALSE, result = $1 
                WHERE id = $2
            ''', result, prediction['id'])
        
        # Log the game result
        await self.db.log_game(
            prediction['user_id'], 
            'PREDICTION', 
            bet_amount, 
            result, 
            payout
        )