"""
Configuration settings for the Crypto Funding Arbitrage System.
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class TradingConfig:
    """Trading parameters and risk settings."""
    capital: float = 10000.0  # USD
    leverage: float = 1.0     # Default 1x (conservative)
    binance_fee: float = 0.0004  # 0.04% (taker fee)
    bybit_fee: float = 0.00055   # 0.055% (taker fee)
    min_funding_diff: float = 0.0005  # 0.05% minimum threshold
    max_positions: int = 20
    min_volume_24h: float = 1000000  # Minimum 24h volume in USD


@dataclass
class AlertConfig:
    """Telegram alert configuration."""
    enabled: bool = False
    bot_token: Optional[str] = None  # Telegram Bot Token
    chat_id: Optional[str] = None    # Telegram Chat ID
    cooldown_seconds: int = 300      # 5 minutes between same-symbol alerts


@dataclass
class APIConfig:
    """API endpoints and settings."""
    binance_base_url: str = "https://fapi.binance.com"
    bybit_base_url: str = "https://api.bybit.com"
    request_timeout: int = 10
    max_retries: int = 3
    retry_delay: float = 1.0


@dataclass
class DashboardConfig:
    """Dashboard visualization settings."""
    refresh_interval: int = 30  # seconds
    top_n_opportunities: int = 20
    color_positive: str = '#2ecc71'  # Green
    color_negative: str = '#e74c3c'  # Red
    color_neutral: str = '#f1c40f'   # Yellow


# Global instances
TRADING = TradingConfig()
ALERTS = AlertConfig()
API = APIConfig()
DASHBOARD = DashboardConfig()


def load_env_config():
    """Load configuration from environment variables."""
    ALERTS.enabled = os.getenv('TELEGRAM_ENABLED', 'false').lower() == 'true'
    ALERTS.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    ALERTS.chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if capital := os.getenv('CAPITAL'):
        TRADING.capital = float(capital)
    if leverage := os.getenv('LEVERAGE'):
        TRADING.leverage = float(leverage)
