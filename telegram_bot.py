"""
Telegram notification system for arbitrage alerts.
"""
import requests
import time
from typing import Optional
from utils.helpers import logger


class TelegramNotifier:
    """Send alerts via Telegram Bot API."""
    
    def __init__(self, bot_token: Optional[str], chat_id: Optional[str]):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.enabled = bool(bot_token and chat_id)
        self.base_url = f"https://api.telegram.org/bot{bot_token}" if bot_token else None
        
    def send_alert(self, opportunity) -> bool:
        """
        Send arbitrage opportunity alert.
        
        Args:
            opportunity: ArbitrageOpportunity object
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.enabled:
            return False
            
        emoji = "🟢" if opportunity.net_profit > 0 else "🔴"
        warning = f"\n⚠️ <b>RISK:</b> {opportunity.risk_warning}" if opportunity.risk_warning else ""
        
        message = f"""
{emoji} <b>Funding Arbitrage Alert</b> {emoji}

<b>Symbol:</b> <code>{opportunity.symbol}</code>
<b>Direction:</b> {opportunity.direction}

<b>Funding Rates:</b>
• Binance: {opportunity.binance_funding:.4%}
• Bybit: {opportunity.bybit_funding:.4%}
• Difference: {abs(opportunity.funding_diff):.4%}

<b>Profitability:</b>
• Est. Profit: ${opportunity.estimated_profit:.2f}
• Total Fees: ${opportunity.fees_total:.2f}
• <b>Net Profit: ${opportunity.net_profit:.2f}</b>
• Position Size: ${opportunity.position_size:,.2f}
{warning}

<i>Alert time: {time.strftime('%Y-%m-%d %H:%M:%S')}</i>
        """
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': True
            }
            
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            logger.info(f"Telegram alert sent for {opportunity.symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            return False
    
    def send_summary(self, opportunities: list) -> bool:
        """Send summary of top opportunities."""
        if not self.enabled or not opportunities:
            return False
            
        top_5 = opportunities[:5]
        message = "📊 <b>Top 5 Arbitrage Opportunities</b>\n\n"
        
        for i, opp in enumerate(top_5, 1):
            profit_emoji = "✅" if opp.net_profit > 0 else "❌"
            message += (
                f"{i}. <b>{opp.symbol}</b>: {abs(opp.funding_diff):.4%} "
                f"({profit_emoji} ${opp.net_profit:.2f})\n"
            )
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Failed to send summary: {e}")
            return False
