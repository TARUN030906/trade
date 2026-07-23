import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from .models import (
    PortfolioSnapshot, PaperOrder, TradeRecord, OrderStatus, OrderSide,
    PositionState, ClosedHolding, ExposureSummary, RiskSummary, PerformanceSummary,
    PositionSide
)
from .ledger import CostBasisCalculator
from .position import PositionManager
from .order_service import PaperOrderService
from .risk import RiskAnalyticsEngine
from .performance import PerformanceEngine

class PortfolioManager:
    """Orchestrates portfolio ledger activity, cash levels, position changes, and metrics generation."""
    
    def __init__(self, id: str, workspace_id: str, initial_cash: float = 100000.0, method: str = "AVERAGE_COST"):
        self.id = id
        self.workspace_id = workspace_id
        
        self.cash_balance = initial_cash
        self.buying_power = initial_cash
        
        self.ledger = CostBasisCalculator(method=method)
        self.position_mgr = PositionManager()
        self.order_service = PaperOrderService()
        
        self.trade_history: List[TradeRecord] = []
        self.equity_curve: List[float] = [initial_cash]
        self.daily_returns: List[float] = [0.0]
        self.trade_pnls: List[float] = []
        
        # Benchmarks tracker
        self.benchmark_returns: List[float] = [0.0]
        
    def execute_order(self, order: PaperOrder, current_price: float) -> Tuple[bool, Optional[str]]:
        """Submits an order through validator and execution queue matching."""
        # Clean ID check
        if not order.id:
            order.id = str(uuid.uuid4())
            
        success, err = self.order_service.submit_order(
            order, self.cash_balance, self.position_mgr.positions, current_price
        )
        if not success:
            return False, err
            
        # Check if immediate fills occurred (e.g. MARKET orders)
        if order.status == OrderStatus.FILLED:
            # Create a trade record manually for market fill transaction
            trade = TradeRecord(
                id=str(uuid.uuid4()),
                order_id=order.id,
                portfolio_id=self.id,
                symbol=order.symbol,
                asset_type=order.asset_type,
                side=order.side,
                quantity=order.filled_quantity,
                price=current_price, # Slippage filled within submit_order could be parsed if needed, but current price represents base
                execution_time=datetime.utcnow(),
                commission=1.0,
                slippage=0.0
            )
            # Remove from service index
            if order.id in self.order_service.active_orders:
                del self.order_service.active_orders[order.id]
                
            self.process_fills([trade])
            
        return True, None
        
    def process_fills(self, fills: List[TradeRecord]):
        """Adjusts cash assets, applies cost basis, and updates positions mapping."""
        for trade in fills:
            self.trade_history.append(trade)
            
            # 1. Cost basis computation
            new_qty, new_avg_price, realized_pnl = self.ledger.process_trade(trade)
            
            # 2. Adjust cash
            trade_val = trade.quantity * trade.price
            if trade.side == OrderSide.BUY:
                self.cash_balance -= (trade_val + trade.commission)
            else:  # OrderSide.SELL
                self.cash_balance += (trade_val - trade.commission)
                
            # Log realized trade PnL
            if realized_pnl != 0.0:
                self.trade_pnls.append(realized_pnl)
                
            # 3. Position tracking updates
            self.position_mgr.apply_trade_to_position(trade, new_qty, new_avg_price, realized_pnl)
            
        # Update buying power
        self.buying_power = max(0.0, self.cash_balance)
        self.update_equity_records()
        
    def process_market_tick(self, symbol: str, current_price: float, prev_close_price: Optional[float] = None):
        """Processes incoming pricing feeds, checks pending limit orders, and runs valuation updates."""
        # Check order triggers
        fills = self.order_service.match_market_tick(symbol, current_price)
        if fills:
            self.process_fills(fills)
            
        # Revise position values
        self.position_mgr.update_valuation(symbol, current_price, prev_close_price)
        self.update_equity_records()
        
    def update_equity_records(self):
        """Appends active valuation updates to historical returns curves."""
        total_market_val = sum(pos.market_value for pos in self.position_mgr.positions.values())
        portfolio_val = self.cash_balance + total_market_val
        
        # Calculate daily returns ratio
        prev_equity = self.equity_curve[-1] if self.equity_curve else portfolio_val
        ret = (portfolio_val - prev_equity) / prev_equity if prev_equity > 0.0 else 0.0
        
        self.equity_curve.append(portfolio_val)
        self.daily_returns.append(ret)
        # benchmark helper (mocked)
        self.benchmark_returns.append(ret * 0.9 + 0.0001)
        
    def generate_snapshot(self) -> PortfolioSnapshot:
        """Assembles and generates the structured, immutable PortfolioSnapshot snapshot."""
        positions = self.position_mgr.positions
        closed = self.position_mgr.closed_holdings
        
        total_mkt_val = sum(pos.market_value for pos in positions.values())
        portfolio_val = self.cash_balance + total_mkt_val
        
        # 1. Compute Exposure Summary
        long_exp = sum(pos.exposure for pos in positions.values() if pos.side == PositionSide.LONG)
        short_exp = sum(pos.exposure for pos in positions.values() if pos.side == PositionSide.SHORT)
        net_exp = long_exp - short_exp
        gross_exp = long_exp + short_exp
        lev = gross_exp / self.cash_balance if self.cash_balance > 0.0 else 1.0
        
        exposure = ExposureSummary(
            long_exposure=float(long_exp),
            short_exposure=float(short_exp),
            net_exposure=float(net_exp),
            gross_exposure=float(gross_exp),
            leverage=float(lev)
        )
        
        # 2. Risk Metrics
        risk = RiskAnalyticsEngine.generate_risk_summary(
            positions, self.cash_balance, self.daily_returns, self.benchmark_returns
        )
        
        # 3. Performance Summary
        perf = PerformanceEngine.generate_performance_summary(
            self.equity_curve, self.daily_returns, self.trade_pnls
        )
        
        # 4. Total Return & PnL
        unrealized = sum(pos.unrealized_pnl for pos in positions.values())
        realized = sum(pos.realized_pnl for pos in positions.values()) + sum(ch.realized_pnl for ch in closed.values())
        daily_pnl_val = sum(pos.daily_pnl for pos in positions.values())
        
        # Initial cash anchor
        initial = self.equity_curve[0] if self.equity_curve else 100000.0
        total_return_pct = (portfolio_val - initial) / initial if initial > 0.0 else 0.0
        
        return PortfolioSnapshot(
            portfolio_id=self.id,
            workspace_id=self.workspace_id,
            timestamp=datetime.utcnow(),
            cash_balance=float(self.cash_balance),
            buying_power=float(self.buying_power),
            open_positions=positions.copy(),
            closed_positions=closed.copy(),
            total_market_value=float(total_mkt_val),
            unrealized_pnl=float(unrealized),
            realized_pnl=float(realized),
            daily_pnl=float(daily_pnl_val),
            total_return=float(total_return_pct),
            exposure_summary=exposure,
            risk_summary=risk,
            performance_summary=perf
        )
