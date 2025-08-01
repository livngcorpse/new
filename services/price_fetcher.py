# services/price_fetcher.py
import aiohttp
import asyncio
import logging
import json
from typing import Dict, Optional
import time

logger = logging.getLogger(__name__)

class PriceFetcher:
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.price_cache = {}
        self.last_update = 0
        self.cache_duration = 15  # seconds
        
        # Supported cryptocurrencies
        self.supported_coins = {
            'BTC': 'bitcoin',
            'ETH': 'ethereum', 
            'SOL': 'solana',
            'ADA': 'cardano',
            'DOT': 'polkadot',
            'MATIC': 'matic-network',
            'LINK': 'chainlink',
            'UNI': 'uniswap',
            'DOGE': 'dogecoin',
            'SHIB': 'shiba-inu'
        }
    
    async def start(self):
        """Initialize HTTP session"""
        self.session = aiohttp.ClientSession()
        # Fetch initial prices
        await self.update_prices()
    
    async def stop(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
    
    async def update_prices(self) -> bool:
        """Fetch latest prices from CoinGecko"""
        if not self.session:
            return False
            
        try:
            coin_ids = ','.join(self.supported_coins.values())
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_ids}&vs_currencies=usd&include_24hr_change=true"
            
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Convert to our format
                    new_cache = {}
                    for symbol, coin_id in self.supported_coins.items():
                        if coin_id in data:
                            new_cache[symbol] = {
                                'price': data[coin_id]['usd'],
                                'change_24h': data[coin_id].get('usd_24h_change', 0),
                                'timestamp': time.time()
                            }
                    
                    self.price_cache = new_cache
                    self.last_update = time.time()
                    logger.info(f"Updated prices for {len(new_cache)} coins")
                    return True
                else:
                    logger.error(f"Failed to fetch prices: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error fetching prices: {e}")
            return False
    
    async def get_price(self, symbol: str) -> Optional[Dict]:
        """Get current price for a cryptocurrency"""
        symbol = symbol.upper()
        
        # Update cache if needed
        if time.time() - self.last_update > self.cache_duration:
            await self.update_prices()
        
        return self.price_cache.get(symbol)
    
    async def get_all_prices(self) -> Dict:
        """Get all cached prices"""
        # Update cache if needed
        if time.time() - self.last_update > self.cache_duration:
            await self.update_prices()
            
        return self.price_cache.copy()
    
    def is_supported(self, symbol: str) -> bool:
        """Check if cryptocurrency is supported"""
        return symbol.upper() in self.supported_coins