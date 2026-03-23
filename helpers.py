"""
Helper utilities for data normalization and formatting.
"""
import logging
from typing import Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def normalize_symbol(symbol: str, exchange: str) -> Optional[str]:
    """
    Normalize symbol names between exchanges.
    
    Args:
        symbol: Raw symbol from exchange
        exchange: Exchange name ('binance' or 'bybit')
        
    Returns:
        Normalized symbol (e.g., 'BTCUSDT') or None if invalid
    """
    if not symbol:
        return None
        
    symbol = symbol.upper().strip()
    
    # Remove specific perpetual suffixes
    if exchange.lower() == 'binance':
        # Binance: BTCUSDT_PERP or BTCUSDT
        symbol = symbol.replace('_PERP', '')
    elif exchange.lower() == 'bybit':
        # Bybit: BTCUSDT or BTC-USDT
        symbol = symbol.replace('-', '')
    
    # Ensure it ends with USDT for perpetuals
    if not symbol.endswith('USDT'):
        return None
        
    return symbol


def funding_to_percent(funding_rate: float) -> float:
    """Convert funding rate to percentage."""
    return float(funding_rate) * 100


def format_currency(value: float) -> str:
    """Format value as currency."""
    return f"${value:,.2f}"


def format_percent(value: float) -> str:
    """Format value as percentage with 4 decimal places."""
    return f"{value:.4f}%"
.getenv('LEVERAGE'):
        TRADING.leverage = float(leverage)
