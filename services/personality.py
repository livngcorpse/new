# 5. Enhanced Bot Responses (services/personality.py)
import random

class BotPersonality:
    @staticmethod
    def get_buy_response(success: bool, symbol: str, amount: float) -> str:
        if success:
            responses = [
                f"🚀 Congrats! You just bought {symbol}. To the moon or to the floor? Place your bets!",
                f"💎 Welcome to the {symbol} holders club! Population: people who hate money.",
                f"⚡ {symbol} acquired! You're either a genius or about to learn an expensive lesson.",
                f"🎯 {symbol} purchased! Remember: buy high, sell low. Wait, that's not right...",
                f"🔥 {symbol} in the bag! May the crypto gods be ever in your favor."
            ]
        else:
            responses = [
                "💸 Insufficient funds! Even fake money runs out sometimes.",
                "🚫 Can't afford it! Time to hit the slots and pray for a miracle.",
                "💔 Broke alert! Your dreams of fake riches will have to wait.",
                "⛔ Not enough cash! Maybe try the dice game for some quick wins?"
            ]
        return random.choice(responses)
    
    @staticmethod
    def get_sell_response(success: bool, symbol: str) -> str:
        if success:
            responses = [
                f"📉 {symbol} sold! Paper hands detected. Hope you didn't sell the bottom!",
                f"💰 {symbol} liquidated! Sometimes the best trade is the one you close.",
                f"🔄 {symbol} dumped! Now watch it pump 200% tomorrow.",
                f"🧻 {symbol} sold! Your portfolio diversity just decreased by one.",
                f"💸 {symbol} cashed out! Profit is profit, even if it's fake."
            ]
        else:
            responses = [
                f"❌ Can't sell what you don't have! {symbol} isn't in your portfolio.",
                f"🚫 No {symbol} to sell! Your portfolio is as empty as your trading skills.",
                f"💀 {symbol} not found! Check your holdings before you wreck your holdings."
            ]
        return random.choice(responses)
    
    @staticmethod
    def get_game_response(game_type: str, won: bool, amount: float) -> str:
        if won:
            win_responses = {
                'coinflip': [
                    f"🪙 Heads you win! ${amount:,.2f} in fake profits!",
                    f"🎉 Lucky flip! The crypto gods smile upon you today.",
                    f"⚡ Coin flip victory! Your fake luck is very real."
                ],
                'slots': [
                    f"🎰 JACKPOT! ${amount:,.2f} in fake winnings!",
                    f"💎 Slot machine champion! The house always wins, except now.",
                    f"🔥 Slots success! Your timing is suspiciously perfect."
                ],
                'dice': [
                    f"🎲 Legendary roll! ${amount:,.2f} earned through pure luck!",
                    f"🏆 Dice master! The RNG gods favor you today.",
                    f"⭐ High roller victory! Your fake fortune grows."
                ]
            }
            return random.choice(win_responses.get(game_type, ["🎉 You won! Lucky you!"]))
        else:
            lose_responses = [
                f"💀 Better luck next time! ${amount:,.2f} lost to the void.",
                f"😅 Ouch! That stings, even with fake money.",
                f"🎯 Close, but no cigar! Try again when you're feeling luckier.",
                f"💔 The house wins again! At least it's not real money.",
                f"🤷‍♂️ Sometimes you're the pigeon, sometimes you're the statue."
            ]
            return random.choice(lose_responses)