"""
Binance Futures API Client
"""
import time
import requests
import pandas as pd
from typing import List, Dict, Optional
from utils.helpers import normalize_symbol, logger


class BinanceClient:
    """Client for fetching Binance Futures funding rate data."""
    
    def __init__(self, base_url: str = "https://fapi.binance.com"):
        self.base_url = base_url
        self.session = requests.Session()
        
    def fetch_funding_rates(self) -> pd.DataFrame:
        """
        Fetch current funding rates from Binance Futures.
        
        Returns:
            DataFrame with columns: [symbol, funding_rate, mark_price, next_funding_time]
        """
        endpoint = f"{self.base_url}/fapi/v1/premiumIndex"
        
        try:
            response = self.session.get(endpoint, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            processed_data = []
            for item in data:
                symbol = normalize_symbol(item.get('symbol'), 'binance')
                
                # Filter only USDT perpetuals
                if not symbol or not symbol.endswith('USDT'):
                    continue
                    
                processed_data.append({
                    'symbol': symbol,
                    'funding_rate': float(item.get('lastFundingRate', 0)),
                    'mark_price': float(item.get('markPrice', 0)),
                    'next_funding_time': item.get('nextFundingTime'),
                    'exchange': 'binance'
                })
            
            df = pd.DataFrame(processed_data)
            logger.info(f"Fetched {len(df)} symbols from Binance")
            return df
            
        except requests.RequestException as e:
            logger.error(f"Error fetching Binance data: {e}")
            return pd.DataFrame()
    
    def get_24h_volume(self) -> Dict[str, float]:
        """Fetch 24h trading volume for liquidity filtering."""
        endpoint = f"{self.base_url}/fapi/v1/ticker/24hr"
        
        try:
            response = self.session.get(endpoint, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            volumes = {}
            for item in data:
                symbol = normalize_symbol(item.get('symbol'), 'binance')
                if symbol and symbol.endswith('USDT'):
                    volumes[symbol] = float(item.get('quoteVolume', 0))
            return volumes
            
        except Exception as e:
            logger.error(f"Error fetching Binance volume: {e}")
            return {}
