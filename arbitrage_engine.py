"""
Arbitrage opportunity detection and analysis.
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from dataclasses import dataclass
from utils.helpers import logger, format_percent


@dataclass
class ArbitrageOpportunity:
    """Represents a single arbitrage opportunity."""
    symbol: str
    binance_funding: float
    bybit_funding: float
    funding_diff: float
    direction: str  # 'LONG_BINANCE_SHORT_BYBIT' or vice versa
    estimated_profit: float
    net_profit: float
    fees_total: float
    position_size: float
    risk_warning: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            'symbol': self.symbol,
            'binance_funding': format_percent(self.binance_funding * 100),
            'bybit_funding': format_percent(self.bybit_funding * 100),
            'funding_diff': format_percent(self.funding_diff * 100),
            'direction': self.direction,
            'estimated_profit': f"${self.estimated_profit:.2f}",
            'net_profit': f"${self.net_profit:.2f}",
            'fees': f"${self.fees_total:.2f}",
            'risk': self.risk_warning or "None"
        }


class ArbitrageEngine:
    """Engine for detecting funding rate arbitrage opportunities."""
    
    def __init__(self, config, calculator):
        self.config = config
        self.calculator = calculator
        self.alert_history = {}  # Track last alert time per symbol
        
    def merge_data(self, binance_df: pd.DataFrame, bybit_df: pd.DataFrame) -> pd.DataFrame:
        """
        Merge Binance and Bybit data on normalized symbols.
        
        Args:
            binance_df: DataFrame from Binance client
            bybit_df: DataFrame from Bybit client
            
        Returns:
            Merged DataFrame with both funding rates
        """
        if binance_df.empty or bybit_df.empty:
            logger.warning("Empty data received from one or both exchanges")
            return pd.DataFrame()
        
        # Merge on symbol
        merged = pd.merge(
            binance_df[['symbol', 'funding_rate', 'mark_price']],
            bybit_df[['symbol', 'funding_rate', 'mark_price']],
            on='symbol',
            suffixes=('_binance', '_bybit'),
            how='inner'
        )
        
        logger.info(f"Merged dataset contains {len(merged)} common symbols")
        return merged
    
    def calculate_opportunities(self, 
                               merged_df: pd.DataFrame,
                               binance_volumes: Dict,
                               bybit_volumes: Dict) -> List[ArbitrageOpportunity]:
        """
        Calculate arbitrage opportunities from merged data.
        
        Args:
            merged_df: Merged DataFrame from both exchanges
            binance_volumes: 24h volume data for Binance
            bybit_volumes: 24h volume data for Bybit
            
        Returns:
            List of ArbitrageOpportunity objects
        """
        opportunities = []
        
        for _, row in merged_df.iterrows():
            symbol = row['symbol']
            
            # Check liquidity
            vol_binance = binance_volumes.get(symbol, 0)
            vol_bybit = bybit_volumes.get(symbol, 0)
            
            if vol_binance < self.config.min_volume_24h or vol_bybit < self.config.min_volume_24h:
                continue
            
            binance_rate = row['funding_rate_binance']
            bybit_rate = row['funding_rate_bybit']
            
            # Calculate difference (Binance - Bybit)
            funding_diff = binance_rate - bybit_rate
            
            # Skip if below threshold
            if abs(funding_diff) < self.config.min_funding_diff:
                continue
            
            # Determine direction
            if funding_diff > 0:
                direction = "SHORT_BINANCE_LONG_BYBIT"
                # Short on Binance (paying), Long on Bybit (receiving)
            else:
                direction = "LONG_BINANCE_SHORT_BYBIT"
                funding_diff = abs(funding_diff)  # Make positive for calc
            
            # Calculate profitability
            calc_result = self.calculator.calculate_profit(
                funding_diff=funding_diff,
                capital=self.config.capital,
                leverage=self.config.leverage
            )
            
            # Risk assessment
            risk_warning = None
            if calc_result['net_profit'] <= 0:
                risk_warning = "UNPROFITABLE_AFTER_FEES"
            elif funding_diff < (self.config.binance_fee + self.config.bybit_fee) * 2:
                risk_warning = "LOW_MARGIN_HIGH_RISK"
            
            opp = ArbitrageOpportunity(
                symbol=symbol,
                binance_funding=binance_rate,
                bybit_funding=bybit_rate,
                funding_diff=binance_rate - bybit_rate,
                direction=direction,
                estimated_profit=calc_result['funding_profit'],
                net_profit=calc_result['net_profit'],
                fees_total=calc_result['total_fees'],
                position_size=calc_result['position_size'],
                risk_warning=risk_warning
            )
            
            opportunities.append(opp)
        
        # Sort by absolute funding difference (descending)
        opportunities.sort(key=lambda x: abs(x.funding_diff), reverse=True)
        return opportunities[:self.config.max_positions]
    
    def should_alert(self, symbol: str, cooldown: int = 300) -> bool:
        """Check if enough time has passed since last alert for this symbol."""
        import time
        current_time = time.time()
        last_alert = self.alert_history.get(symbol, 0)
        
        if current_time - last_alert > cooldown:
            self.alert_history[symbol] = current_time
            return True
        return False
gger.error(f"Error fetching Binance volume: {e}")
            return {}
