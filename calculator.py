"""
Profit and loss calculations for arbitrage positions.
"""
from typing import Dict
from dataclasses import dataclass


@dataclass
class ProfitResult:
    """Result of profit calculation."""
    position_size: float
    funding_profit: float
    total_fees: float
    net_profit: float
    roi_percent: float
    break_even_diff: float


class ProfitCalculator:
    """Calculate profitability of funding rate arbitrage."""
    
    def __init__(self, binance_fee: float, bybit_fee: float):
        self.binance_fee = binance_fee
        self.bybit_fee = bybit_fee
        
    def calculate_profit(self, 
                        funding_diff: float, 
                        capital: float, 
                        leverage: float) -> Dict:
        """
        Calculate profit for a funding arbitrage trade.
        
        Args:
            funding_diff: Absolute funding rate difference (0.001 = 0.1%)
            capital: Initial capital in USD
            leverage: Leverage multiplier
            
        Returns:
            Dictionary with profit calculations
        """
        # Position size with leverage
        position_size = capital * leverage
        
        # Funding profit (assuming 8-hour funding period, 3 times per day)
        # Note: This is for one funding period
        funding_profit = position_size * funding_diff
        
        # Total fees (entry + exit on both exchanges)
        # 2 trades per exchange (open + close)
        total_fees = position_size * (self.binance_fee + self.bybit_fee) * 2
        
        # Net profit
        net_profit = funding_profit - total_fees
        
        # ROI on capital
        roi_percent = (net_profit / capital) * 100 if capital > 0 else 0
        
        # Break-even funding difference
        break_even = (self.binance_fee + self.bybit_fee) * 2
        
        return {
            'position_size': position_size,
            'funding_profit': funding_profit,
            'total_fees': total_fees,
            'net_profit': net_profit,
            'roi_percent': roi_percent,
            'break_even_diff': break_even
        }
    
    def get_risk_metrics(self, 
                        funding_diff: float, 
                        slippage: float = 0.0005) -> Dict:
        """
        Calculate additional risk metrics.
        
        Args:
            funding_diff: Current funding difference
            slippage: Expected slippage per trade (0.0005 = 0.05%)
            
        Returns:
            Risk metrics dictionary
        """
        # Total cost including slippage (2 entries, 2 exits)
        total_slippage_cost = slippage * 4
        
        # Minimum profitable difference
        min_profitable = self.break_even_threshold() + total_slippage_cost
        
        # Safety margin
        safety_margin = (funding_diff - min_profitable) / funding_diff if funding_diff > 0 else 0
        
        return {
            'min_profitable_diff': min_profitable,
            'safety_margin': safety_margin,
            'slippage_risk': 'HIGH' if safety_margin < 0.2 else 'MEDIUM' if safety_margin < 0.5 else 'LOW'
        }
    
    def break_even_threshold(self) -> float:
        """Calculate minimum funding difference to break even."""
        return (self.binance_fee + self.bybit_fee) * 2
