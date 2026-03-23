"""
Main execution script for Crypto Funding Arbitrage System.
"""
import time
import sys
from datetime import datetime

# Import modules
from config import TRADING, ALERTS, API, DASHBOARD, load_env_config
from data.binance_client import BinanceClient
from data.bybit_client import BybitClient
from core.arbitrage_engine import ArbitrageEngine
from core.calculator import ProfitCalculator
from alerts.telegram_bot import TelegramNotifier
from dashboard.heatmap import ArbitrageDashboard
from utils.helpers import logger


class FundingArbitrageSystem:
    """Main system orchestrator."""
    
    def __init__(self):
        # Load environment variables
        load_env_config()
        
        # Initialize clients
        self.binance = BinanceClient(API.binance_base_url)
        self.bybit = BybitClient(API.bybit_base_url)
        
        # Initialize core components
        self.calculator = ProfitCalculator(
            binance_fee=TRADING.binance_fee,
            bybit_fee=TRADING.bybit_fee
        )
        self.engine = ArbitrageEngine(TRADING, self.calculator)
        self.notifier = TelegramNotifier(ALERTS.bot_token, ALERTS.chat_id)
        self.dashboard = ArbitrageDashboard(DASHBOARD)
        
        self.running = False
        
    def fetch_data(self):
        """Fetch data from both exchanges."""
        logger.info("Fetching data from exchanges...")
        
        binance_data = self.binance.fetch_funding_rates()
        bybit_data = self.bybit.fetch_funding_rates()
        
        # Fetch volumes for liquidity filtering
        binance_volumes = self.binance.get_24h_volume()
        bybit_volumes = self.bybit.get_24h_volume()
        
        return binance_data, bybit_data, binance_volumes, bybit_volumes
    
    def process_cycle(self):
        """Execute one full cycle of fetching and processing."""
        try:
            # Fetch data
            binance_df, bybit_df, binance_vol, bybit_vol = self.fetch_data()
            
            if binance_df.empty or bybit_df.empty:
                logger.warning("Skipping cycle due to missing data")
                return
            
            # Merge and calculate
            merged = self.engine.merge_data(binance_df, bybit_df)
            opportunities = self.engine.calculate_opportunities(
                merged, binance_vol, bybit_vol
            )
            
            # Display results
            self.dashboard.display_console(opportunities)
            
            # Update visual dashboard
            self.dashboard.update(opportunities)
            
            # Send alerts for high-value opportunities
            if ALERTS.enabled:
                for opp in opportunities:
                    if abs(opp.funding_diff) > TRADING.min_funding_diff * 2:
                        if self.engine.should_alert(opp.symbol, ALERTS.cooldown_seconds):
                            self.notifier.send_alert(opp)
            
            logger.info(f"Cycle complete. Found {len(opportunities)} opportunities.")
            
        except Exception as e:
            logger.error(f"Error in processing cycle: {e}", exc_info=True)
    
    def run(self):
        """Main execution loop."""
        logger.info("Starting Crypto Funding Arbitrage System...")
        logger.info(f"Configuration: Capital=${TRADING.capital}, "
                   f"Leverage={TRADING.leverage}x, "
                   f"Min Diff={TRADING.min_funding_diff*100}%")
        
        # Setup dashboard
        self.dashboard.setup()
        
        self.running = True
        
        try:
            while self.running:
                self.process_cycle()
                logger.info(f"Sleeping for {DASHBOARD.refresh_interval} seconds...")
                time.sleep(DASHBOARD.refresh_interval)
                
        except KeyboardInterrupt:
            logger.info("Shutdown requested by user")
            self.shutdown()
    
    def run_once(self):
        """Run single iteration (for testing)."""
        self.process_cycle()
    
    def shutdown(self):
        """Cleanup and shutdown."""
        self.running = False
        self.dashboard.close()
        logger.info("System shutdown complete")


def main():
    """Entry point."""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║          CRYPTO FUNDING ARBITRAGE SYSTEM                     ║
    ║              Binance vs Bybit                                ║
    ╚══════════════════════════════════════════════════════════════╝
    
    Press Ctrl+C to stop
    """)
    
    system = FundingArbitrageSystem()
    
    # Check if run in test mode (single iteration)
    if len(sys.argv) > 1 and sys.argv[1] == '--test':
        system.run_once()
    else:
        system.run()


if __name__ == "__main__":
    main()
   )
        print("="*100)
        
    def close(self):
        """Close the dashboard."""
        plt.close(self.fig)
