import uuid
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from .models import StrategyDefinition, BacktestConfig, BacktestResult, TradeLog, OrderSide
from .compiler import StrategyCompiler
from .rule_engine import RuleEngine
from .risk_engine import PositionSizer, RiskRuleEngine
from .analytics import PerformanceAnalytics

class BacktestEngine:
    @staticmethod
    def run(
        strategy: StrategyDefinition,
        df: pd.DataFrame,
        config: BacktestConfig,
        sector_mapping: Dict[str, str] = None
    ) -> BacktestResult:
        """
        Runs historical simulation over the provided candle series.
        Expects df columns: ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        """
        # Calculate technical indicators
        df_enriched = StrategyCompiler.calculate_indicators(df, strategy)
        rule_engine = RuleEngine(strategy)
        
        # Backtest states
        cash = config.initial_capital
        portfolio_value = cash
        peak_portfolio_value = cash
        daily_starting_value = cash
        
        # Position tracking: {symbol: {qty, entry_price, entry_time, peak_price}}
        open_positions = {}
        trade_logs = []
        equity_curve = []
        daily_returns = []
        
        # For daily starting value checks
        last_date = None
        
        # Ensure timestamp exists
        if "timestamp" not in df_enriched.columns:
            df_enriched["timestamp"] = pd.date_range(start="2026-01-01", periods=len(df_enriched), freq="5min").strftime("%Y-%m-%d %H:%M:%S")

        # Replay bar by bar
        for idx in range(len(df_enriched)):
            row = df_enriched.iloc[idx]
            timestamp = str(row["timestamp"])
            close_price = float(row["close"])
            high_price = float(row["high"])
            low_price = float(row["low"])
            
            # Daily reset checks
            current_date = timestamp.split(" ")[0] if " " in timestamp else timestamp
            if current_date != last_date:
                daily_starting_value = portfolio_value
                last_date = current_date
                
            # Update open positions peak price and check exits
            symbols_to_exit = []
            for symbol, pos in list(open_positions.items()):
                # Track maximum price for trailing stop
                if close_price > pos["peak_price"]:
                    pos["peak_price"] = close_price
                
                # Check stop loss
                exit_reason = None
                sl = strategy.exit_rules.stop_loss_pct
                if sl is not None and close_price <= pos["entry_price"] * (1.0 - sl):
                    exit_reason = "STOP_LOSS"
                
                # Check take profit target
                tp = strategy.exit_rules.target_pct
                if tp is not None and close_price >= pos["entry_price"] * (1.0 + tp):
                    exit_reason = "TAKE_PROFIT"
                    
                # Check trailing stop
                trail = strategy.exit_rules.trailing_pct
                if trail is not None and close_price <= pos["peak_price"] * (1.0 - trail):
                    exit_reason = "TRAILING_STOP"
                    
                # Check indicator exit signal
                if not exit_reason and rule_engine.check_exit_signal(df_enriched, idx):
                    exit_reason = "INDICATOR_EXIT"
                    
                if exit_reason:
                    # Execute Close
                    qty = pos["qty"]
                    # Apply slippage, commission, spread
                    slip_pct = config.slippage_bps / 10000.0
                    comm_pct = config.commission_bps / 10000.0
                    spread_pct = config.spread_bps / 10000.0
                    
                    # Exit price adjusted (Sell side)
                    fill_price = close_price * (1.0 - slip_pct - spread_pct / 2.0)
                    execution_cost = qty * fill_price * comm_pct
                    realized_val = qty * fill_price - execution_cost
                    
                    pnl = realized_val - (qty * pos["entry_price"])
                    cash += realized_val
                    
                    trade_logs.append(TradeLog(
                        trade_id=str(uuid.uuid4())[:8],
                        symbol=symbol,
                        side=OrderSide.SELL,
                        qty=qty,
                        entry_price=pos["entry_price"],
                        exit_price=fill_price,
                        entry_time=pos["entry_time"],
                        exit_time=timestamp,
                        pnl=pnl,
                        exit_reason=exit_reason
                    ))
                    symbols_to_exit.append(symbol)
                    
            # Clear exited positions
            for symbol in symbols_to_exit:
                del open_positions[symbol]
                
            # Check entry rules if no open position
            for symbol in strategy.instruments:
                if symbol not in open_positions:
                    # Check entry signal
                    if rule_engine.check_entry_signal(df_enriched, idx):
                        # Calculate position sizing (get ATR if available)
                        atr_val = None
                        target_atr_col = next((ind.name for ind in strategy.indicators if ind.type.upper() == "ATR"), None)
                        if target_atr_col and target_atr_col in df_enriched.columns:
                            atr_val = float(df_enriched.iat[idx, df_enriched.columns.get_loc(target_atr_col)])
                            
                        qty = PositionSizer.calculate_size(strategy, symbol, close_price, cash, atr_val)
                        if qty > 0:
                            # Apply slippage, commission, spread
                            slip_pct = config.slippage_bps / 10000.0
                            comm_pct = config.commission_bps / 10000.0
                            spread_pct = config.spread_bps / 10000.0
                            
                            # Entry price adjusted (Buy side)
                            fill_price = close_price * (1.0 + slip_pct + spread_pct / 2.0)
                            cash_required = qty * fill_price
                            commission_cost = cash_required * comm_pct
                            total_charge = cash_required + commission_cost
                            
                            if cash >= total_charge:
                                # Apply Risk Checks
                                current_allocs = {s: p["qty"] * close_price for s, p in open_positions.items()}
                                is_safe, err_msg = RiskRuleEngine.check_risk_rules(
                                    strategy.risk_rules,
                                    portfolio_value,
                                    peak_portfolio_value,
                                    daily_starting_value,
                                    symbol,
                                    cash_required,
                                    current_allocs,
                                    sector_mapping
                                )
                                
                                if is_safe:
                                    cash -= total_charge
                                    open_positions[symbol] = {
                                        "qty": qty,
                                        "entry_price": fill_price,
                                        "entry_time": timestamp,
                                        "peak_price": fill_price
                                    }
            
            # Recalculate Portfolio snapshot value
            positions_market_value = sum(pos["qty"] * close_price for pos in open_positions.values())
            portfolio_value = cash + positions_market_value
            if portfolio_value > peak_portfolio_value:
                peak_portfolio_value = portfolio_value
                
            # Log equity point
            equity_curve.append({
                "timestamp": timestamp,
                "equity": portfolio_value,
                "cash": cash
            })
            
        # Compile Performance metrics
        metrics = PerformanceAnalytics.calculate(trade_logs, equity_curve, config.initial_capital)
        
        # Populate daily returns
        eq_series = pd.Series([pt["equity"] for pt in equity_curve])
        daily_returns_series = eq_series.pct_change().dropna()
        daily_returns = [{"idx": i, "return": float(r)} for i, r in enumerate(daily_returns_series)]

        return BacktestResult(
            strategy_id=strategy.id,
            total_trades=len(trade_logs),
            win_rate=metrics["win_rate"],
            net_profit=metrics["net_profit"],
            max_drawdown=metrics["max_drawdown"],
            sharpe_ratio=metrics["sharpe_ratio"],
            sortino_ratio=metrics["sortino_ratio"],
            calmar_ratio=metrics["calmar_ratio"],
            profit_factor=metrics["profit_factor"],
            ulcer_index=metrics["ulcer_index"],
            trades=trade_logs,
            equity_curve=equity_curve,
            daily_returns=daily_returns
        )
