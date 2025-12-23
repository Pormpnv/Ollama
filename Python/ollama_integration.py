"""
Ollama AI Integration Module
Purpose: Interface with local Ollama for advanced market analysis
"""

import requests
import json
import logging
from typing import Dict, Any, List
from config import CONFIG

logger = logging.getLogger(__name__)


class OllamaAnalyzer:
    """Interface with Ollama local AI model"""
    
    def __init__(self, model: str = None, base_url: str = None):
        """
        Initialize Ollama analyzer
        Args:
            model: Model name (default from CONFIG)
            base_url: Ollama base URL (default from CONFIG)
        """
        self.model = model or CONFIG['ollama_model']
        self.base_url = base_url or CONFIG['ollama_url']
        self.generate_endpoint = f"{self.base_url}/api/generate"
        self.embeddings_endpoint = f"{self.base_url}/api/embeddings"
        self.tags_endpoint = f"{self.base_url}/api/tags"
        
        logger.info(f"Initialized OllamaAnalyzer with model: {self.model}")
    
    def health_check(self) -> bool:
        """Check if Ollama service is running"""
        try:
            response = requests.get(self.tags_endpoint, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama health check failed: {str(e)}")
            return False
    
    def build_analysis_prompt(self, analysis_data: Dict[str, Any]) -> str:
        """
        Build simple analysis prompt for Ollama (TinyLLama needs very simple format)
        
        Args:
            analysis_data: Combined technical, news, and option data
            
        Returns:
            Formatted prompt string
        """
        technical = analysis_data.get('technical', {})
        price = technical.get('price', 0)
        ohlc = technical.get('ohlc', {})
        indicators = technical.get('indicators', {})
        pivot = technical.get('pivot', {})
        
        # ULTRA-MINIMAL PROMPT - NO EXAMPLES TO AVOID CONFUSION
        prompt = f"""You are a gold market analyst. Analyze this data and respond with ONLY valid JSON.

Data:
Price: {price}
Open: {ohlc.get('open', 0)}
High: {ohlc.get('high', 0)}
Low: {ohlc.get('low', 0)}
RSI: {indicators.get('rsi14', 0)}

Create JSON with three fields:
1. bias: type BULLISH or BEARISH
2. action: type BUY or SELL
3. confidence: number from 0 to 100

Return ONLY the JSON. Nothing else. No explanation."""
        return prompt
    
    def analyze(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send analysis data to Ollama and get AI decision
        
        Args:
            analysis_data: Combined market analysis data
            
        Returns:
            Dictionary with AI analysis results
        """
        try:
            prompt = self.build_analysis_prompt(analysis_data)
            
            logger.info("Sending analysis prompt to Ollama...")
            
            # Check health first
            if not self.health_check():
                logger.error("Ollama service is not available")
                return self._get_default_response()
            
            # Send request to Ollama
            response = requests.post(
                self.generate_endpoint,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.7,
                    "top_p": 0.9
                },
                timeout=120  # Increase timeout for AI processing
            )
            
            if response.status_code != 200:
                logger.error(f"Ollama request failed: {response.status_code}")
                return self._get_default_response()
            
            # Parse response
            response_data = response.json()
            ai_response = response_data.get('response', '')
            
            logger.info(f"Ollama response received: {ai_response[:200]}...")
            
            # Extract JSON from response
            analysis_result = self._parse_ai_response(ai_response)
            
            return analysis_result
            
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return self._get_default_response()
        except Exception as e:
            logger.error(f"Error in Ollama analysis: {str(e)}")
            return self._get_default_response()
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from AI response text with improved parsing
        
        Args:
            response_text: Raw text response from Ollama
            
        Returns:
            Parsed JSON dictionary
        """
        try:
            # Try to find and parse JSON object
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            
            if start >= 0 and end > start:
                json_str = response_text[start:end]
                try:
                    result = json.loads(json_str)
                    logger.info(f"JSON parsed successfully: {result}")
                    return self._enrich_ai_response(result)
                except json.JSONDecodeError as e:
                    logger.warning(f"JSON parse error: {str(e)} - trying text fallback")
            
            # Fallback: Extract information from text
            logger.info("Using text extraction fallback...")
            return self._extract_from_text(response_text)
            
        except Exception as e:
            logger.error(f"Error parsing AI response: {str(e)}")
            return self._get_default_response()
    
    def _extract_from_text(self, text: str) -> Dict[str, Any]:
        """Extract trading decision from plain text response"""
        try:
            text_upper = text.upper()
            
            # Detect bias
            bias = 'NEUTRAL'
            if 'BULLISH' in text_upper:
                bias = 'BULLISH'
            elif 'BEARISH' in text_upper:
                bias = 'BEARISH'
            
            # Detect action
            action = 'HOLD'
            if 'BUY' in text_upper and 'SELL' not in text_upper.split('BUY')[0]:
                action = 'BUY'
            elif 'SELL' in text_upper and 'BUY' not in text_upper.split('SELL')[0]:
                action = 'SELL'
            
            # Extract confidence (look for numbers 0-100)
            import re
            confidence = 50
            conf_match = re.search(r'confidence[:\s]+(\d{1,3})', text_upper)
            if conf_match:
                confidence = min(100, max(0, int(conf_match.group(1))))
            
            logger.info(f"Text extraction: bias={bias}, action={action}, confidence={confidence}%")
            
            return {
                'bias': bias,
                'action': action,
                'entry_point': 0,
                'stop_loss': 0,
                'take_profit': 0,
                'risk_reward_ratio': 1.0,
                'confidence': confidence,
                'reasoning': f'AI analyzed: {text[:150]}...',
                'risks': ['Text parsing fallback - limited analysis'],
                'time_frame': 'short-term'
            }
        except Exception as e:
            logger.error(f"Text extraction error: {str(e)}")
            return self._get_default_response()
    
    def _enrich_ai_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich AI response with default fields"""
        # Handle typo: "biais" -> "bias"
        if 'biais' in result and 'bias' not in result:
            result['bias'] = result.pop('biais')
        
        # Handle typo: "BULLETISH" -> "BULLISH"
        if isinstance(result.get('bias'), str):
            if result['bias'].upper() == 'BULLETISH':
                result['bias'] = 'BULLISH'
        
        # Add missing fields with defaults
        enriched = {
            'bias': result.get('bias', 'NEUTRAL'),
            'action': result.get('action', 'HOLD'),
            'entry_point': result.get('entry', 0),
            'stop_loss': result.get('stop_loss', 0),
            'take_profit': result.get('take_profit', 0),
            'risk_reward_ratio': result.get('risk_reward_ratio', 1.0),
            'confidence': result.get('confidence', 50),
            'reasoning': result.get('reasoning', 'No reasoning provided'),
            'risks': result.get('risks', []),
            'time_frame': result.get('time_frame', 'short-term')
        }
        return enriched
    
    def _parse_text_response(self, text: str) -> Dict[str, Any]:
        """
        Extract trading signal from natural language AI response
        
        Args:
            text: Natural language response from AI
            
        Returns:
            Parsed trading signal
        """
        text_lower = text.lower()
        
        # Detect bias
        bias = 'NEUTRAL'
        if 'bullish' in text_lower:
            bias = 'BULLISH'
        elif 'bearish' in text_lower:
            bias = 'BEARISH'
        
        # Detect action
        action = 'HOLD'
        if bias == 'BULLISH':
            action = 'BUY'
        elif bias == 'BEARISH':
            action = 'SELL'
        
        # Estimate confidence based on keyword strength
        confidence = 50
        if 'strong' in text_lower or 'very' in text_lower:
            confidence = 75
        if 'likely' in text_lower or 'probable' in text_lower:
            confidence = 65
        
        logger.info(f"Text parsing: bias={bias}, action={action}, confidence={confidence}%")
        
        return {
            'bias': bias,
            'action': action,
            'entry_point': 0,
            'stop_loss': 0,
            'take_profit': 0,
            'risk_reward_ratio': 1.0,
            'confidence': confidence,
            'reasoning': f'AI analyzed: {text[:100]}...',
            'risks': ['Limited analysis'],
            'time_frame': 'short-term'
        }
    
    def _get_default_response(self) -> Dict[str, Any]:
        """Get default HOLD response when AI analysis fails"""
        return {
            'bias': 'NEUTRAL',
            'action': 'HOLD',
            'entry_point': 0,
            'stop_loss': 0,
            'take_profit': 0,
            'risk_reward_ratio': 0,
            'confidence': 0,
            'reasoning': 'AI analysis unavailable. Default to HOLD.',
            'risks': ['System unavailable'],
            'time_frame': 'unknown'
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about current model"""
        try:
            response = requests.post(
                f"{self.base_url}/api/show",
                json={"name": self.model},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
        except Exception as e:
            logger.error(f"Error getting model info: {str(e)}")
            return {}
    
    def list_available_models(self) -> List[str]:
        """List all available models in Ollama"""
        try:
            response = requests.get(self.tags_endpoint, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                return models
            else:
                return []
        except Exception as e:
            logger.error(f"Error listing models: {str(e)}")
            return []
