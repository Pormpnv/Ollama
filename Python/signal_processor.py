"""
Signal Processor Module
Purpose: Process AI analysis and generate trading signals
"""

import logging
from typing import Dict, Any
from config import CONFIG

logger = logging.getLogger(__name__)


class SignalProcessor:
    """Process AI analysis and generate trading signals"""
    
    def __init__(self):
        """Initialize signal processor"""
        self.min_confidence = CONFIG.get('min_confidence_threshold', 60)
        self.position_size = CONFIG.get('default_position_size', 0.1)
        
    def process(self, ai_decision: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process AI decision and generate trading signal using Pivot Points
        
        Args:
            ai_decision: Decision from Ollama AI
            market_data: Current market data with pivot/support/resistance
            
        Returns:
            Trading signal dictionary ready for MT5
        """
        try:
            # Extract AI decision components
            action = ai_decision.get('action', 'HOLD')
            confidence = ai_decision.get('confidence', 0)
            bias = ai_decision.get('bias', 'NEUTRAL')
            reasoning = ai_decision.get('reasoning', '')
            
            # Validate confidence threshold
            if confidence < self.min_confidence:
                logger.warning(f"Confidence {confidence}% below threshold {self.min_confidence}%")
                action = 'HOLD'
            
            # Get pivot and support/resistance levels
            pivot_data = market_data.get('technical', {}).get('pivot', {})
            current_price = market_data.get('technical', {}).get('price', 0)
            
            pivot = pivot_data.get('pivot', 0)
            support1 = pivot_data.get('support1', 0)
            resistance1 = pivot_data.get('resistance1', 0)
            
            # Calculate Entry, SL, TP based on action and Pivot Points
            entry_point, stop_loss, take_profit = self._calculate_sl_tp_from_pivot(
                action, current_price, pivot, support1, resistance1
            )
            
            # Validate risk/reward ratio
            rr_ratio = self._calculate_risk_reward_ratio(action, entry_point, stop_loss, take_profit)
            if action in ['BUY', 'SELL'] and rr_ratio < 1.0:
                logger.warning(f"Risk/Reward ratio {rr_ratio:.2f} below 1.0, reducing confidence")
                confidence = max(0, confidence - 20)
            
            # Generate trading signal
            signal = {
                'action': action,
                'entry': round(entry_point, 2),
                'stop_loss': round(stop_loss, 2),
                'take_profit': round(take_profit, 2),
                'position_size': self.position_size,
                'confidence': confidence,
                'bias': bias,
                'risk_reward_ratio': round(rr_ratio, 2),
                'reasoning': reasoning,
                'validation': self._validate_signal(
                    action, entry_point, stop_loss, take_profit, market_data
                )
            }
            
            logger.info(f"Generated signal: {action} Entry:{entry_point:.2f} SL:{stop_loss:.2f} TP:{take_profit:.2f} RR:{rr_ratio:.2f}")
            
            return signal
            
        except Exception as e:
            logger.error(f"Error processing signal: {str(e)}")
            return self._get_default_hold_signal()
    
    def _validate_signal(self, action: str, entry: float, sl: float, tp: float, 
                        market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate trading signal
        
        Args:
            action: Trading action (BUY/SELL/HOLD)
            entry: Entry price
            sl: Stop loss price
            tp: Take profit price
            market_data: Current market data
            
        Returns:
            Validation results
        """
        validation = {
            'is_valid': True,
            'warnings': [],
            'errors': []
        }
        
        try:
            current_price = market_data.get('technical', {}).get('price', 0)
            
            if action == 'BUY':
                # Validate BUY signal
                if entry <= 0:
                    validation['errors'].append("Invalid entry price for BUY")
                    validation['is_valid'] = False
                
                if sl >= entry:
                    validation['errors'].append(f"Stop loss {sl} must be below entry {entry}")
                    validation['is_valid'] = False
                
                if tp <= entry:
                    validation['errors'].append(f"Take profit {tp} must be above entry {entry}")
                    validation['is_valid'] = False
                
                # Check if entry is too far from current price
                distance = abs(entry - current_price) / current_price * 100
                if distance > 2:
                    validation['warnings'].append(f"Entry is {distance:.2f}% away from current price")
            
            elif action == 'SELL':
                # Validate SELL signal
                if entry <= 0:
                    validation['errors'].append("Invalid entry price for SELL")
                    validation['is_valid'] = False
                
                if sl <= entry:
                    validation['errors'].append(f"Stop loss {sl} must be above entry {entry}")
                    validation['is_valid'] = False
                
                if tp >= entry:
                    validation['errors'].append(f"Take profit {tp} must be below entry {entry}")
                    validation['is_valid'] = False
                
                # Check if entry is too far from current price
                distance = abs(entry - current_price) / current_price * 100
                if distance > 2:
                    validation['warnings'].append(f"Entry is {distance:.2f}% away from current price")
            
            # Check for reasonable stop loss distance
            if action != 'HOLD':
                sl_distance = abs(entry - sl) / entry * 10000  # In pips
                if sl_distance < 10:
                    validation['warnings'].append(f"Stop loss is too close ({sl_distance:.1f} pips)")
                elif sl_distance > 500:
                    validation['warnings'].append(f"Stop loss is too far ({sl_distance:.1f} pips)")
        
        except Exception as e:
            logger.error(f"Error validating signal: {str(e)}")
            validation['errors'].append(str(e))
            validation['is_valid'] = False
        
        return validation
    
    def filter_signal(self, signal: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply risk management filters to signal
        
        Args:
            signal: Trading signal to filter
            
        Returns:
            Filtered signal
        """
        try:
            validation = signal.get('validation', {})
            action = signal.get('action', 'HOLD')
            confidence = signal.get('confidence', 0)
            
            # Check for errors
            if validation.get('errors'):
                logger.error(f"Signal validation errors: {validation['errors']}")
                signal['action'] = 'HOLD'
                return signal
            
            # Apply filters
            if confidence < self.min_confidence:
                logger.warning(f"Confidence {confidence}% below minimum, filtering to HOLD")
                signal['action'] = 'HOLD'
            
            return signal
            
        except Exception as e:
            logger.error(f"Error filtering signal: {str(e)}")
            return self._get_default_hold_signal()
    
    def _get_default_hold_signal(self) -> Dict[str, Any]:
        """Get default HOLD signal"""
        return {
            'action': 'HOLD',
            'entry': 0,
            'stop_loss': 0,
            'take_profit': 0,
            'position_size': 0,
            'confidence': 0,
            'bias': 'NEUTRAL',
            'risk_reward_ratio': 0,
            'reasoning': 'Default HOLD signal',
            'validation': {
                'is_valid': True,
                'warnings': [],
                'errors': []
            }
        }
    
    def _calculate_sl_tp_from_pivot(self, action: str, current_price: float, 
                                    pivot: float, support1: float, resistance1: float) -> tuple:
        """
        Calculate Entry, SL, TP using Pivot Points or fixed pips
        
        Args:
            action: BUY, SELL, or HOLD
            current_price: Current market price
            pivot: Pivot point
            support1: Support level 1
            resistance1: Resistance level 1
            
        Returns:
            (entry_point, stop_loss, take_profit)
        """
        if action == 'BUY':
            # BUY Setup:
            # Entry: Current price
            # SL: 20 pips below entry
            # TP: 40 pips above entry (2:1 risk/reward)
            entry = current_price
            stop_loss = current_price - 0.20      # 20 pips below
            take_profit = current_price + 0.40    # 40 pips above
            
            logger.info(f"BUY Setup: Entry={entry:.2f}, SL={stop_loss:.2f}, TP={take_profit:.2f}")
            return entry, stop_loss, take_profit
        
        elif action == 'SELL':
            # SELL Setup:
            # Entry: Current price
            # SL: 20 pips above entry
            # TP: 40 pips below entry (2:1 risk/reward)
            entry = current_price
            stop_loss = current_price + 0.20      # 20 pips above
            take_profit = current_price - 0.40    # 40 pips below
            
            logger.info(f"SELL Setup: Entry={entry:.2f}, SL={stop_loss:.2f}, TP={take_profit:.2f}")
            return entry, stop_loss, take_profit
        
        else:  # HOLD
            return 0, 0, 0
    
    def _calculate_risk_reward_ratio(self, action: str, entry: float, 
                                     stop_loss: float, take_profit: float) -> float:
        """
        Calculate risk/reward ratio
        
        Args:
            action: BUY, SELL, or HOLD
            entry: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            
        Returns:
            Risk/Reward ratio
        """
        if action == 'HOLD' or entry == 0:
            return 0
        
        risk = abs(entry - stop_loss)
        reward = abs(take_profit - entry)
        
        if risk == 0:
            return 0
        
        return reward / risk if reward > 0 else 0
    
    def apply_money_management(self, signal: Dict[str, Any], account_balance: float) -> Dict[str, Any]:
        """
        Apply money management rules
        
        Args:
            signal: Trading signal
            account_balance: Current account balance
            
        Returns:
            Signal with adjusted position size
        """
        try:
            action = signal.get('action', 'HOLD')
            
            if action == 'HOLD':
                signal['position_size'] = 0
                return signal
            
            # Calculate position size based on risk
            entry = signal.get('entry', 0)
            stop_loss = signal.get('stop_loss', 0)
            
            if entry > 0 and stop_loss > 0:
                risk_per_trade = account_balance * 0.01  # Risk 1% per trade
                risk_distance = abs(entry - stop_loss)
                
                if risk_distance > 0:
                    position_size = risk_per_trade / risk_distance
                    
                    # Cap position size
                    max_position_size = account_balance / (entry * 100)  # Max 1% of equity
                    position_size = min(position_size, max_position_size)
                    
                    signal['position_size'] = round(position_size, 2)
                else:
                    signal['position_size'] = self.position_size
            else:
                signal['position_size'] = self.position_size
            
            return signal
            
        except Exception as e:
            logger.error(f"Error in money management: {str(e)}")
            signal['position_size'] = self.position_size
            return signal
