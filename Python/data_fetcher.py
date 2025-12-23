"""
Data Fetcher Module
Purpose: Fetch news sentiment and options market data
"""

import requests
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import feedparser
from config import CONFIG

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Fetch and analyze news sentiment for forex/crypto"""
    
    def __init__(self):
        """Initialize news fetcher"""
        self.sources = CONFIG.get('news_sources', {})
        self.cache = {}
        self.cache_duration = 300  # 5 minutes
        
    def fetch_sentiment(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch news sentiment for a symbol
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD', 'BTCUSD')
            
        Returns:
            Dictionary with sentiment data
        """
        try:
            # Check cache
            if symbol in self.cache:
                cached_data, timestamp = self.cache[symbol]
                if (datetime.now() - timestamp).seconds < self.cache_duration:
                    logger.info(f"Using cached sentiment for {symbol}")
                    return cached_data
            
            # Fetch from ForexFactory
            ff_sentiment = self._fetch_forexfactory(symbol)
            
            # Fetch from Investing.com
            investing_sentiment = self._fetch_investing_com(symbol)
            
            # Combine results
            combined = self._combine_sentiment(ff_sentiment, investing_sentiment)
            
            # Cache result
            self.cache[symbol] = (combined, datetime.now())
            
            return combined
            
        except Exception as e:
            logger.error(f"Error fetching sentiment for {symbol}: {str(e)}")
            return self._get_default_sentiment()
    
    def _fetch_forexfactory(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch news from ForexFactory
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Sentiment data from ForexFactory
        """
        try:
            # ForexFactory economic calendar
            url = "https://www.forexfactory.com/calendar.php"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
                'Referer': 'https://www.forexfactory.com/',
                'Connection': 'keep-alive'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Parse HTML
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract high impact events
                events = []
                rows = soup.find_all('tr', class_='calendar__row')
                
                for row in rows[:5]:  # Top 5 events
                    try:
                        event_cell = row.find('td', class_='calendar__cell--event')
                        impact_cell = row.find('td', class_='calendar__cell--impact')
                        
                        if event_cell and impact_cell:
                            event_name = event_cell.get_text(strip=True)
                            impact = impact_cell.find('span')
                            
                            if impact:
                                impact_level = len(impact.find_all('span'))  # 1=Low, 2=Medium, 3=High
                                events.append({
                                    'event': event_name,
                                    'impact': 'High' if impact_level == 3 else ('Medium' if impact_level == 2 else 'Low')
                                })
                    except:
                        pass
                
                if events:
                    logger.info(f"ForexFactory: Fetched {len(events)} events")
                    return {
                        'source': 'ForexFactory',
                        'events': events,
                        'sentiment': 'NEUTRAL'
                    }
            
            elif response.status_code == 403:
                logger.warning("ForexFactory blocked (403 Forbidden) - skipping news data")
                return {
                    'source': 'ForexFactory',
                    'events': [],
                    'sentiment': 'NEUTRAL',
                    'note': 'Temporarily blocked'
                }
            
            else:
                logger.warning(f"ForexFactory request failed: {response.status_code}")
                return {}
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"ForexFactory connection error: {str(e)}")
            return {
                'source': 'ForexFactory',
                'events': [],
                'sentiment': 'NEUTRAL'
            }
        except Exception as e:
            logger.error(f"Error fetching ForexFactory: {str(e)}")
            return {}
    
    def _fetch_investing_com(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch news from Investing.com (simulated)
        Note: Direct scraping may be blocked; consider using API if available
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Sentiment data from Investing.com
        """
        try:
            # This is a placeholder - Investing.com requires special handling
            # Consider using NewsAPI or similar service instead
            
            sentiment_score = 0.0  # -1.0 to 1.0
            
            return {
                'source': 'Investing',
                'sentiment_score': sentiment_score,
                'news_count': 0
            }
            
        except Exception as e:
            logger.error(f"Error fetching Investing.com: {str(e)}")
            return {}
    
    def _combine_sentiment(self, ff_data: Dict, investing_data: Dict) -> Dict[str, Any]:
        """
        Combine sentiment from multiple sources
        
        Args:
            ff_data: ForexFactory data
            investing_data: Investing.com data
            
        Returns:
            Combined sentiment analysis
        """
        # Determine overall sentiment based on event impact
        events = ff_data.get('events', [])
        
        high_impact = sum(1 for e in events if e.get('impact') == 'High')
        
        if high_impact >= 2:
            sentiment = 'HIGH_VOLATILITY'
            score = 0.0
        else:
            sentiment = 'NEUTRAL'
            score = 0.0
        
        return {
            'sentiment': sentiment,
            'score': score,
            'events': events,
            'economic_impact': 'High' if high_impact >= 2 else 'Medium' if high_impact == 1 else 'Low',
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_default_sentiment(self) -> Dict[str, Any]:
        """Get default neutral sentiment"""
        return {
            'sentiment': 'NEUTRAL',
            'score': 0.0,
            'events': [],
            'economic_impact': 'Low',
            'timestamp': datetime.now().isoformat()
        }


class OptionDataFetcher:
    """Fetch options market data (Put/Call ratio, Open Interest, IV)"""
    
    def __init__(self):
        """Initialize option data fetcher"""
        self.cache = {}
        self.cache_duration = 600  # 10 minutes
        
    def fetch_option_data(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch options market data
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Dictionary with options data
        """
        try:
            # Check cache
            if symbol in self.cache:
                cached_data, timestamp = self.cache[symbol]
                if (datetime.now() - timestamp).seconds < self.cache_duration:
                    logger.info(f"Using cached options data for {symbol}")
                    return cached_data
            
            # Fetch data
            option_data = {}
            
            # For Forex symbols, try to fetch from crypto options (if applicable)
            if symbol.endswith('USD') or symbol in ['BTCUSD', 'ETHUSD']:
                option_data = self._fetch_crypto_options(symbol)
            else:
                option_data = self._fetch_stock_options(symbol)
            
            # Cache result
            self.cache[symbol] = (option_data, datetime.now())
            
            return option_data
            
        except Exception as e:
            logger.error(f"Error fetching options data for {symbol}: {str(e)}")
            return self._get_default_option_data()
    
    def _fetch_crypto_options(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch cryptocurrency options data
        
        Args:
            symbol: Crypto symbol
            
        Returns:
            Options data
        """
        try:
            # Example: Fetch from Coinglass API (if available)
            # This is a placeholder - implement based on actual data source
            
            return {
                'source': 'Coinglass',
                'put_call_ratio': 1.5,  # Example value
                'oi_calls': 0,  # Open Interest for calls
                'oi_puts': 0,   # Open Interest for puts
                'implied_volatility': 0.35,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching crypto options: {str(e)}")
            return {}
    
    def _fetch_stock_options(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch stock options data
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Options data
        """
        try:
            # This would integrate with stock options data provider
            # Example: YahooFinance, Tradier API, etc.
            
            return {
                'source': 'YahooFinance',
                'put_call_ratio': 1.2,
                'oi_calls': 0,
                'oi_puts': 0,
                'implied_volatility': 0.25,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error fetching stock options: {str(e)}")
            return {}
    
    def _get_default_option_data(self) -> Dict[str, Any]:
        """Get default options data"""
        return {
            'put_call_ratio': 1.0,
            'oi_calls': 0,
            'oi_puts': 0,
            'implied_volatility': 0.0,
            'timestamp': datetime.now().isoformat()
        }
    
    def analyze_put_call_ratio(self, ratio: float) -> Dict[str, Any]:
        """
        Analyze Put/Call ratio for trading signals
        
        Args:
            ratio: Put/Call ratio value
            
        Returns:
            Analysis and interpretation
        """
        if ratio > 2.0:
            interpretation = "EXTREME_BEARISH (Oversold)"
            signal = "BUY_SIGNAL"
        elif ratio > 1.5:
            interpretation = "BEARISH"
            signal = "CONSIDER_BUY"
        elif ratio > 1.0:
            interpretation = "SLIGHTLY_BEARISH"
            signal = "NEUTRAL"
        elif ratio > 0.7:
            interpretation = "SLIGHTLY_BULLISH"
            signal = "NEUTRAL"
        elif ratio > 0.5:
            interpretation = "BULLISH"
            signal = "CONSIDER_SELL"
        else:
            interpretation = "EXTREME_BULLISH (Overbought)"
            signal = "SELL_SIGNAL"
        
        return {
            'ratio': ratio,
            'interpretation': interpretation,
            'signal': signal,
            'contrarian_play': ratio > 1.5 or ratio < 0.7
        }
