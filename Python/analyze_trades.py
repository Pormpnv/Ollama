"""
Trade Performance Analyzer
Analyzes trade_log.csv to calculate win rate, risk/reward, and provide recommendations
"""

import pandas as pd
import os
from datetime import datetime

LOG_FILE = "../trade_log.csv"

def load_trades():
    """Load trades from CSV"""
    if not os.path.exists(LOG_FILE):
        print(f"❌ File not found: {LOG_FILE}")
        print("📝 Make sure EA has executed at least 1 trade first")
        return None
    
    try:
        df = pd.read_csv(LOG_FILE)
        return df
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None

def analyze_performance(df):
    """Calculate performance metrics"""
    
    # Filter completed trades (Status = CLOSED)
    closed_trades = df[df['WinLoss'].notna()].copy()
    
    if len(closed_trades) == 0:
        print("⏳ No closed trades yet. Waiting for first trade to complete...")
        return None
    
    # Calculate metrics
    total_trades = len(closed_trades)
    winning_trades = len(closed_trades[closed_trades['WinLoss'] == 'WIN'])
    losing_trades = len(closed_trades[closed_trades['WinLoss'] == 'LOSS'])
    
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    # Calculate average pips
    wins = closed_trades[closed_trades['WinLoss'] == 'WIN']['ActualPips']
    losses = closed_trades[closed_trades['WinLoss'] == 'LOSS']['ActualPips']
    
    avg_win_pips = wins.mean() if len(wins) > 0 else 0
    avg_loss_pips = abs(losses.mean()) if len(losses) > 0 else 0
    
    risk_reward_ratio = avg_win_pips / avg_loss_pips if avg_loss_pips > 0 else 0
    
    # Calculate consecutive wins/losses
    win_loss_series = closed_trades['WinLoss'].values
    max_consecutive_wins = 0
    max_consecutive_losses = 0
    current_wins = 0
    current_losses = 0
    
    for result in win_loss_series:
        if result == 'WIN':
            current_wins += 1
            max_consecutive_wins = max(max_consecutive_wins, current_wins)
            current_losses = 0
        else:
            current_losses += 1
            max_consecutive_losses = max(max_consecutive_losses, current_losses)
            current_wins = 0
    
    total_pips = closed_trades['ActualPips'].sum()
    
    return {
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'win_rate': win_rate,
        'avg_win_pips': round(avg_win_pips, 2),
        'avg_loss_pips': round(avg_loss_pips, 2),
        'risk_reward_ratio': round(risk_reward_ratio, 2),
        'max_consecutive_wins': max_consecutive_wins,
        'max_consecutive_losses': max_consecutive_losses,
        'total_pips': round(total_pips, 2)
    }

def print_analysis(metrics):
    """Display analysis results"""
    print("\n" + "="*60)
    print("📊 HYBRID EA - TRADE PERFORMANCE ANALYSIS")
    print("="*60)
    
    print(f"\n📈 Overall Statistics:")
    print(f"  Total Trades: {metrics['total_trades']}")
    print(f"  ✅ Wins: {metrics['winning_trades']} ({metrics['win_rate']:.1f}%)")
    print(f"  ❌ Losses: {metrics['losing_trades']} ({100-metrics['win_rate']:.1f}%)")
    
    print(f"\n💰 Profitability:")
    print(f"  Avg Win: {metrics['avg_win_pips']:+.1f} pips")
    print(f"  Avg Loss: {metrics['avg_loss_pips']:+.1f} pips")
    print(f"  Total Pips: {metrics['total_pips']:+.1f}")
    
    print(f"\n⚖️  Risk/Reward Ratio: {metrics['risk_reward_ratio']:.2f}")
    if metrics['risk_reward_ratio'] >= 1.5:
        print("  ✅ EXCELLENT (≥1.5) - Good risk management")
    elif metrics['risk_reward_ratio'] >= 1.0:
        print("  ✔️  ACCEPTABLE (1.0-1.5) - Reasonable")
    else:
        print("  ⚠️  POOR (<1.0) - Need to adjust SL/TP")
    
    print(f"\n🔄 Streaks:")
    print(f"  Max Consecutive Wins: {metrics['max_consecutive_wins']}")
    print(f"  Max Consecutive Losses: {metrics['max_consecutive_losses']}")
    
    print(f"\n{'='*60}")
    print_recommendations(metrics)
    print(f"{'='*60}\n")

def print_recommendations(metrics):
    """Provide adjustment recommendations"""
    print("\n💡 Recommendations:")
    
    if metrics['win_rate'] < 50:
        print("  ⚠️  Win Rate < 50% - INCREASE confidence threshold from 70% → 75-80%")
        print("  💬 Or expand data sources (news, geopolitical risk)")
    elif metrics['win_rate'] < 60:
        print("  ⚠️  Win Rate < 60% - Consider raising threshold to 72-75%")
    elif metrics['win_rate'] >= 70:
        print("  ✅ Win Rate ≥ 70% - System performing well!")
        print("  📈 Can optionally lower threshold to 65% for more trades")
    
    if metrics['risk_reward_ratio'] < 1.0:
        print(f"  ⚠️  Risk/Reward < 1.0 - ADJUST SL/TP:")
        print(f"      • Increase TP from 40 pips → 50-60 pips")
        print(f"      • Decrease SL from 20 pips → 15 pips")
    elif metrics['risk_reward_ratio'] >= 2.0:
        print(f"  ✅ Risk/Reward ≥ 2.0 - Excellent! Can tighten SL if desired")
    
    if metrics['max_consecutive_losses'] >= 5:
        print(f"  ⚠️  {metrics['max_consecutive_losses']} consecutive losses - System may be in drawdown")
        print("      Monitor closely, consider raising confidence threshold temporarily")

if __name__ == "__main__":
    print("🔄 Loading trade log...")
    df = load_trades()
    
    if df is not None:
        print(f"✅ Loaded {len(df)} trades")
        
        metrics = analyze_performance(df)
        if metrics:
            print_analysis(metrics)
        else:
            print("\n⏳ Waiting for trades to complete...")
            print("   Check back after 1-2 weeks of trading")
    else:
        print("❌ Cannot analyze - check EA logs")
