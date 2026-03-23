"""
Bybit API Client
"""
import requests
import pandas as pd
from typing import Dict
from utils.helpers import normalize_symbol, logger


class BybitClient:
    """Client for fetching Bybit Linear Perpetual funding rate data."""
    
    def __init__(self, base_url: str = "https://api.bybit.com"):
        self.base_url = base_url
        self.session = requests.Session()
        
    def fetch_funding_rates(self) -> pd.DataFrame:
        """
        Fetch current funding rates from Bybit Linear Perpetuals.
        
        Returns:
            DataFrame with columns: [symbol, funding_rate, mark_price, next_funding_time]
        """
        endpoint = f"{self.base_url}/v5/market/tickers"
        params = {'category': 'linear'}
        
        try:
            response = self.session.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('retCode') != 0:
                logger.error(f"Bybit API error: {result.get('retMsg')}")
                return pd.DataFrame()
            
            data = result.get('result', {}).get('list', [])
            
            processed_data = []
            for item in data:
                symbol = normalize_symbol(item.get('symbol'), 'bybit')
                
                # Filter only USDT perpetuals
                if not symbol or not symbol.endswith('USDT'):
                    continue
                
                # Bybit returns funding rate as string
                funding_rate = float(item.get('fundingRate', 0))
                
                processed_data.append({
                    'symbol': symbol,
                    'funding_rate': funding_rate,
                    'mark_price': float(item.get('markPrice', 0)),
                    'next_funding_time': item.get('nextFundingTime'),
                    'exchange': 'bybit',
                    'volume_24h': float(item.get('turnover24h', 0))
                })
            
            df = pd.DataFrame(processed_data)
            logger.info(f"Fetched {len(df)} symbols from Bybit")
            return df
            
        except requests.RequestException as e:
            logger.error(f"Error fetching Bybit data: {e}")
            return pd.DataFrame()
    
    def get_24h_volume(self) -> Dict[str, float]:
        """Extract 24h volume from funding rates endpoint (Bybit includes it there)."""
        df = self.fetch_funding_rates()
        if df.empty:
            return {}
        return dict(zip(df['symbol'], df.get('volume_24h', 0)))
gger.error(f"Error fetching Binance volume: {e}")
            return {}
