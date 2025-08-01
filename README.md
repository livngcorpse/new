# README.md
# 🎮 Fake Crypto Trading Bot

A comprehensive Telegram bot that simulates cryptocurrency trading using real-time prices with fake money. Features include portfolio management, gambling games, leaderboards, and price predictions.

## ✨ Features

### 💼 Trading System
- **Real-time Prices**: Live crypto prices from CoinGecko API
- **Portfolio Management**: Buy/sell crypto with fake money
- **Supported Coins**: BTC, ETH, SOL, ADA, DOT, MATIC, LINK, UNI, DOGE, SHIB
- **Trade History**: Complete transaction logging

### 🎲 Gambling Games
- **Coin Flip**: 50/50 chance to double your bet
- **Slot Machine**: Multi-tier payouts with jackpots
- **Dice Roll**: 1-100 roll with tier-based rewards
- **Price Predictions**: Bet on crypto price direction (10-minute windows)

### 🏆 Social Features
- **Leaderboards**: Rankings by net worth
- **User Statistics**: Trade counts, portfolio diversity
- **Competitive Elements**: Daily/weekly challenges

### 🛡️ Security & Performance
- **Rate Limiting**: Prevents spam and abuse
- **Price Caching**: Optimized API usage
- **Database Persistence**: PostgreSQL with async operations
- **Error Handling**: Comprehensive logging and recovery

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Telegram Bot Token (from @BotFather)

### Installation

1. **Clone and Setup**
```bash
git clone <repository>
cd crypto-trading-bot
pip install -r requirements.txt
```

2. **Database Setup**
```bash
# Install PostgreSQL (Ubuntu/Debian)
sudo apt update
sudo apt install postgresql postgresql-contrib

# Create database
sudo -u postgres psql -f setup.sql
```

3. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your credentials:
# BOT_TOKEN=your_bot_token_from_botfather
# DATABASE_URL=postgresql://crypto_bot_user:your_password@localhost:5432/crypto_bot
```

4. **Run the Bot**
```bash
python bot.py
```

## 📋 Bot Commands

### Trading Commands
- `/start` - Register and get starting balance ($10,000 fake)
- `/portfolio` - View current holdings and net worth
- `/prices` - Display current cryptocurrency prices
- `/buy <CRYPTO> <AMOUNT>` - Buy crypto (e.g., `/buy BTC 1000`)
- `/sell <CRYPTO>` - Sell all holdings of specified crypto

### Gaming Commands
- `/coinflip <amount>` - 50/50 chance to double bet
- `/slots <amount>` - Slot machine with multiple payout tiers
- `/roll <amount>` - Dice roll (95-100: x5, 80-94: x2, <80: lose)
- `/predict <CRYPTO> <up/down> <amount>` - Price prediction game

### Social Commands
- `/leaderboard` - View top traders by net worth
- `/help` - Display all available commands

## 🎯 Game Mechanics

### Slot Machine Payouts
- 💎💎💎 = x50 (Jackpot!)
- 🎰🎰🎰 = x25 (Mega Win)
- 3 of a kind = x10
- 2 matching = x2

### Dice Roll Rewards
- Roll 95-100: x5 multiplier (Legendary!)
- Roll 80-94: x2 multiplier (Win!)
- Roll 1-79: Lose bet

### Price Predictions
- 10-minute prediction windows
- Correct prediction: 2x payout
- Wrong prediction: Lose bet
- Based on real price movements

## 🏗️ Architecture

### Core Components
- **Database Layer**: AsyncPG with PostgreSQL
- **Price Service**: CoinGecko API integration with caching
- **Portfolio Manager**: Real-time portfolio valuation
- **Game Engine**: All gambling mechanics
- **Rate Limiting**: Command cooldowns and spam protection

### Database Schema
- `users` - User profiles and balances
- `trades` - Transaction history
- `predictions` - Active price bets
- `game_logs` - Gambling activity
- `missions` - Daily/weekly challenges

## 🌟 Deployment Options

### Option 1: Railway (Recommended)
1. Fork this repository
2. Connect to [Railway](https://railway.app)
3. Add environment variables
4. Deploy with PostgreSQL addon

### Option 2: Heroku
1. Create Heroku app
2. Add Heroku Postgres addon
3. Set environment variables
4. Deploy via Git

### Option 3: DigitalOcean App Platform
1. Create new app from GitHub
2. Add managed PostgreSQL database
3. Configure environment variables
4. Deploy

### Option 4: VPS Deployment
```bash
# Install dependencies
sudo apt update
sudo apt install python3-pip postgresql nginx

# Setup application
git clone <your-repo>
cd crypto-trading-bot
pip3 install -r requirements.txt

# Setup systemd service
sudo cp crypto-bot.service /etc/systemd/system/
sudo systemctl enable crypto-bot
sudo systemctl start crypto-bot
```

## 🎨 Bot Personality

The bot includes humorous responses and sarcastic comments:
- "You just bought the top. Bravo, investor of the year."
- "Losing money has never been this fun."
- "Paper hands detected! Hope you didn't sell the bottom..."
- "Remember: this is fake money. But your regret? That's real."

## 🔧 Configuration

### Environment Variables
```env
BOT_TOKEN=your_telegram_bot_token
DATABASE_URL=postgresql://user:pass@host:port/dbname
COINGECKO_API_KEY=optional_for_higher_rate_limits
```

### Customizable Settings (config.py)
- Starting balance: $10,000 (configurable)
- Min/Max bet amounts: $10 - $10,000
- Price cache duration: 15 seconds
- Rate limiting cooldowns
- Supported cryptocurrencies

## 📊 Monitoring & Logs

The bot includes comprehensive logging for:
- All trades and transactions
- Game results and payouts
- API failures and recoveries
- User activity patterns
- System performance metrics

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This bot is for entertainment purposes only. No real money is involved. All trading and gambling is simulated using fake currency. The bot uses real cryptocurrency prices for realism but all transactions are fictional.

## 🆘 Support

For issues and questions:
1. Check the GitHub Issues page
2. Review the logs for error messages
3. Ensure all environment variables are set correctly
4. Verify database connectivity

---

**Remember: This is fake money, but the fun is real!** 🎮💰