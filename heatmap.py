"""
Real-time heatmap dashboard for arbitrage opportunities.
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import pandas as pd
from typing import List
import numpy as np


class ArbitrageDashboard:
    """Live heatmap dashboard for funding arbitrage."""
    
    def __init__(self, config):
        self.config = config
        self.fig = None
        self.ax = None
        self.color_map = {
            'positive': config.color_positive,
            'negative': config.color_negative,
            'neutral': config.color_neutral
        }
        
    def setup(self):
        """Initialize the matplotlib figure."""
        plt.style.use('seaborn-v0_8-darkgrid')
        self.fig, self.ax = plt.subplots(figsize=(14, 10))
        self.fig.suptitle('Crypto Funding Rate Arbitrage Heatmap', 
                         fontsize=16, fontweight='bold')
        plt.ion()  # Interactive mode
        plt.show(block=False)
        
    def update(self, opportunities: List):
        """
        Update the heatmap with new data.
        
        Args:
            opportunities: List of ArbitrageOpportunity objects
        """
        if not opportunities:
            print("No opportunities to display")
            return
            
        # Prepare data
        df_data = []
        for opp in opportunities[:self.config.top_n_opportunities]:
            df_data.append({
                'Symbol': opp.symbol.replace('USDT', ''),
                'Binance': opp.binance_funding * 100,
                'Bybit': opp.bybit_funding * 100,
                'Diff': opp.funding_diff * 100,
                'Net Profit': opp.net_profit,
                'Direction': 'Short B / Long Y' if opp.funding_diff > 0 else 'Long B / Short Y'
            })
        
        df = pd.DataFrame(df_data)
        
        # Clear previous plot
        self.ax.clear()
        
        # Create heatmap data
        heatmap_data = df[['Binance', 'Bybit', 'Diff']].set_index(df['Symbol'])
        
        # Color mapping based on difference
        colors = []
        for val in heatmap_data['Diff']:
            if val > 0.05:
                colors.append(self.color_map['positive'])
            elif val < -0.05:
                colors.append(self.color_map['negative'])
            else:
                colors.append(self.color_map['neutral'])
        
        # Plot heatmap
        sns.heatmap(
            heatmap_data,
            annot=True,
            fmt='.4f',
            cmap='RdYlGn',
            center=0,
            linewidths=0.5,
            cbar_kws={'label': 'Funding Rate (%)'},
            ax=self.ax,
            vmin=-0.1,
            vmax=0.1
        )
        
        self.ax.set_title(
            f'Live Funding Rates | Refresh: {self.config.refresh_interval}s | '
            f'Capital: ${self.config.capital:,.0f} | Leverage: {self.config.leverage}x',
            fontsize=12,
            pad=20
        )
        
        # Add text table for profitability
        table_text = []
        for _, row in df.head(10).iterrows():
            profit_str = f"${row['Net Profit']:.2f}"
            table_text.append([row['Symbol'], f"{row['Diff']:.4f}%", profit_str, row['Direction']])
        
        # Adjust layout and draw
        plt.tight_layout()
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
        
    def display_console(self, opportunities: List):
        """Display opportunities in terminal/console."""
        print("\n" + "="*100)
        print(f"{'SYMBOL':<12} {'BINANCE':<12} {'BYBIT':<12} {'DIFF':<12} {'NET PROFIT':<15} {'DIRECTION':<25}")
        print("="*100)
        
        for opp in opportunities[:10]:
            direction_short = "Short B/Long Y" if opp.funding_diff > 0 else "Long B/Short Y"
            print(
                f"{opp.symbol:<12} "
                f"{opp.binance_funding*100:<12.4f} "
                f"{opp.bybit_funding*100:<12.4f} "
                f"{opp.funding_diff*100:<12.4f} "
                f"${opp.net_profit:<14.2f} "
                f"{direction_short:<25}"
            )
        print("="*100)
        
    def close(self):
        """Close the dashboard."""
        plt.close(self.fig)
