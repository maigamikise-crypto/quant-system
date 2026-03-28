# -*- coding: utf-8 -*-
"""
Backtest service layer
"""
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Dict, Any, List

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pyquant.data.models import DailyKline
from pyquant.data.database import get_session
from pyquant.strategy.examples import MAStrategy, MACDStrategy, RSIStrategy
from pyquant.strategy.dual_moving_average import DualMovingAverageStrategy
from pyquant.backtest.engine import BacktestEngine, BacktestConfig
from pyquant.backtest.report import BacktestReport
from pyquant.backtest.metrics import PerformanceMetricsCalculator
from pyquant.backtest.portfolio import PortfolioBacktester, StrategyWeight, PortfolioBacktestConfig

from backend.schemas.backtest import (
    BacktestReportResponse,
    TradeRecordResponse,
    DailyValueResponse,
    StrategyWeightConfig,
)


# 策略注册表
STRATEGY_REGISTRY = {
    "MA_Strategy": {
        "class": MAStrategy,
        "display_name": "双均线策略",
        "description": "当短期均线上穿长期均线时买入，下穿时卖出",
        "category": "trend",
        "parameters": [
            {"name": "short_period", "type": "int", "default": 5, "min_value": 1, "max_value": 100, "description": "短期均线周期"},
            {"name": "long_period", "type": "int", "default": 20, "min_value": 1, "max_value": 200, "description": "长期均线周期"},
        ]
    },
    "Dual_MA_Strategy": {
        "class": DualMovingAverageStrategy,
        "display_name": "双均线策略",
        "description": "金叉买入 (短周期上穿长周期), 死叉卖出。支持止损止盈。",
        "category": "trend",
        "parameters": DualMovingAverageStrategy.get_parameter_schema(),
    },
    "MACD_Strategy": {
        "class": MACDStrategy,
        "display_name": "MACD策略",
        "description": "DIF上穿DEA买入，下穿卖出",
        "category": "trend",
        "parameters": [
            {"name": "fast_period", "type": "int", "default": 12, "min_value": 1, "max_value": 50, "description": "快线周期"},
            {"name": "slow_period", "type": "int", "default": 26, "min_value": 1, "max_value": 100, "description": "慢线周期"},
            {"name": "signal_period", "type": "int", "default": 9, "min_value": 1, "max_value": 50, "description": "信号线周期"},
        ]
    },
    "RSI_Strategy": {
        "class": RSIStrategy,
        "display_name": "RSI策略",
        "description": "RSI低于超卖线买入，高于超买线卖出",
        "category": "oscillator",
        "parameters": [
            {"name": "period", "type": "int", "default": 14, "min_value": 1, "max_value": 50, "description": "RSI周期"},
            {"name": "oversold", "type": "float", "default": 30.0, "min_value": 0, "max_value": 50, "description": "超卖线"},
            {"name": "overbought", "type": "float", "default": 70.0, "min_value": 50, "max_value": 100, "description": "超买线"},
        ]
    }
}


# 回测历史记录存储 (内存存储，生产环境应使用数据库)
_backtest_history: Dict[str, Dict] = {}


class BacktestService:
    """回测服务"""

    def __init__(self):
        pass

    def get_available_strategies(self) -> List[Dict]:
        """获取可用策略列表"""
        strategies = []
        for name, info in STRATEGY_REGISTRY.items():
            strategies.append({
                "name": name,
                "display_name": info["display_name"],
                "description": info["description"],
                "category": info["category"],
                "parameters": info["parameters"]
            })
        return strategies

    def get_strategy_info(self, strategy_name: str) -> Optional[Dict]:
        """获取策略详情"""
        if strategy_name in STRATEGY_REGISTRY:
            info = STRATEGY_REGISTRY[strategy_name]
            return {
                "name": strategy_name,
                "display_name": info["display_name"],
                "description": info["description"],
                "category": info["category"],
                "parameters": info["parameters"]
            }
        return None

    def validate_parameters(self, strategy_name: str, parameters: Dict[str, Any]) -> tuple[bool, str, List[str]]:
        """
        验证策略参数

        Returns:
            (是否有效, 消息, 错误列表)
        """
        if strategy_name not in STRATEGY_REGISTRY:
            return False, f"策略 {strategy_name} 不存在", [f"策略 {strategy_name} 不存在"]

        strategy_info = STRATEGY_REGISTRY[strategy_name]
        errors = []

        for param in strategy_info["parameters"]:
            param_name = param["name"]
            if param_name in parameters:
                value = parameters[param_name]

                # 类型检查
                if param["type"] == "int":
                    if not isinstance(value, int):
                        try:
                            value = int(value)
                        except (ValueError, TypeError):
                            errors.append(f"参数 {param_name} 必须是整数")
                            continue
                elif param["type"] == "float":
                    if not isinstance(value, (int, float)):
                        try:
                            value = float(value)
                        except (ValueError, TypeError):
                            errors.append(f"参数 {param_name} 必须是数字")
                            continue

                # 范围检查
                if param.get("min_value") is not None and value < param["min_value"]:
                    errors.append(f"参数 {param_name} 不能小于 {param['min_value']}")
                if param.get("max_value") is not None and value > param["max_value"]:
                    errors.append(f"参数 {param_name} 不能大于 {param['max_value']}")

        if errors:
            return False, "参数验证失败", errors
        return True, "参数验证通过", []

    def run_backtest(
        self,
        ts_code: str,
        strategy_name: str,
        start_date: date,
        end_date: date,
        initial_cash: Decimal = Decimal("1000000"),
        parameters: Optional[Dict[str, Any]] = None,
    ) -> BacktestReport:
        """
        运行回测

        Args:
            ts_code: 股票代码
            strategy_name: 策略名称
            start_date: 开始日期
            end_date: 结束日期
            initial_cash: 初始资金
            parameters: 策略参数

        Returns:
            回测报告
        """
        if strategy_name not in STRATEGY_REGISTRY:
            raise ValueError(f"策略 {strategy_name} 不存在")

        # 获取策略类和参数
        strategy_info = STRATEGY_REGISTRY[strategy_name]
        strategy_class = strategy_info["class"]

        # 准备策略参数
        strategy_params = {}
        if parameters:
            for param in strategy_info["parameters"]:
                if param["name"] in parameters:
                    strategy_params[param["name"]] = parameters[param["name"]]

        # 创建策略实例
        strategy = strategy_class(**strategy_params)

        # 获取K线数据
        session = get_session()
        from sqlalchemy import select
        query = select(DailyKline).where(
            DailyKline.ts_code == ts_code,
            DailyKline.trade_date >= start_date,
            DailyKline.trade_date <= end_date,
        ).order_by(DailyKline.trade_date)

        result = session.execute(query)
        klines = result.scalars().all()
        session.close()

        if not klines:
            raise ValueError(f"未找到股票 {ts_code} 在 {start_date} 至 {end_date} 的K线数据")

        # 转换为DataFrame
        import pandas as pd
        data = pd.DataFrame([
            {
                "ts_code": k.ts_code,
                "trade_date": k.trade_date,
                "open": float(k.open) if k.open else None,
                "high": float(k.high) if k.high else None,
                "low": float(k.low) if k.low else None,
                "close": float(k.close) if k.close else None,
                "volume": k.volume,
                "amount": float(k.amount) if k.amount else None,
            }
            for k in klines
        ])

        # 创建回测引擎
        config = BacktestConfig(initial_cash=initial_cash)
        engine = BacktestEngine(strategy=strategy, config=config)

        # 运行回测
        report = engine.run(data)

        return report

    def run_portfolio_backtest(
        self,
        ts_code: str,
        strategies: List[StrategyWeightConfig],
        start_date: date,
        end_date: date,
        initial_cash: Decimal = Decimal("1000000"),
    ) -> tuple:
        """
        运行多策略组合回测

        Args:
            ts_code: 股票代码
            strategies: 策略权重配置列表
            start_date: 开始日期
            end_date: 结束日期
            initial_cash: 初始资金

        Returns:
            (组合回测报告, 策略对比列表)
        """
        import pandas as pd

        # 验证权重和
        total_weight = sum(s.weight for s in strategies)
        if abs(total_weight - 1.0) > 0.01:
            raise ValueError(f"策略权重之和必须为1，当前为{total_weight:.2f}")

        # 获取K线数据
        session = get_session()
        from sqlalchemy import select
        query = select(DailyKline).where(
            DailyKline.ts_code == ts_code,
            DailyKline.trade_date >= start_date,
            DailyKline.trade_date <= end_date,
        ).order_by(DailyKline.trade_date)

        result = session.execute(query)
        klines = result.scalars().all()
        session.close()

        if not klines:
            raise ValueError(f"未找到股票 {ts_code} 在 {start_date} 至 {end_date} 的K线数据")

        # 转换为DataFrame
        data = pd.DataFrame([
            {
                "ts_code": k.ts_code,
                "trade_date": k.trade_date,
                "open": float(k.open) if k.open else None,
                "high": float(k.high) if k.high else None,
                "low": float(k.low) if k.low else None,
                "close": float(k.close) if k.close else None,
                "volume": k.volume,
                "amount": float(k.amount) if k.amount else None,
            }
            for k in klines
        ])

        # 构建策略权重列表
        strategy_weights = []
        for sw in strategies:
            if sw.strategy_name not in STRATEGY_REGISTRY:
                raise ValueError(f"策略 {sw.strategy_name} 不存在")

            strategy_info = STRATEGY_REGISTRY[sw.strategy_name]
            strategy_class = strategy_info["class"]

            # 准备策略参数
            strategy_params = {}
            if sw.parameters:
                for param in strategy_info["parameters"]:
                    if param["name"] in sw.parameters:
                        strategy_params[param["name"]] = sw.parameters[param["name"]]

            # 创建策略实例
            strategy = strategy_class(**strategy_params)

            strategy_weights.append(StrategyWeight(
                strategy=strategy,
                weight=Decimal(str(sw.weight)),
                name=sw.strategy_name,
            ))

        # 创建组合回测配置
        config = PortfolioBacktestConfig(initial_cash=initial_cash)

        # 创建组合回测器
        backtester = PortfolioBacktester(strategies=strategy_weights, config=config)

        # 运行组合回测
        report = backtester.run(data)

        # 获取策略对比
        comparison_df = backtester.get_strategy_comparison()
        comparison_list = []
        if not comparison_df.empty:
            for _, row in comparison_df.iterrows():
                comparison_list.append({
                    "strategy": row["strategy"],
                    "total_return": float(row["total_return"]),
                    "annual_return": float(row["annual_return"]),
                    "max_drawdown": float(row["max_drawdown"]),
                    "sharpe_ratio": float(row["sharpe_ratio"]),
                    "win_rate": float(row["win_rate"]),
                    "total_trades": int(row["total_trades"]),
                })

        return report, comparison_list

    def save_backtest_result(
        self,
        ts_code: str,
        strategy_name: str,
        start_date: date,
        end_date: date,
        report: BacktestReport,
    ) -> str:
        """保存回测结果，返回记录ID"""
        record_id = str(uuid.uuid4())
        _backtest_history[record_id] = {
            "id": record_id,
            "ts_code": ts_code,
            "strategy_name": strategy_name,
            "start_date": start_date,
            "end_date": end_date,
            "total_return": float(report.total_return),
            "report": report,
            "created_at": datetime.now().isoformat(),
        }
        return record_id

    def get_backtest_history(self, limit: int = 20) -> List[Dict]:
        """获取回测历史记录"""
        records = list(_backtest_history.values())
        records.sort(key=lambda x: x["created_at"], reverse=True)
        return records[:limit]

    def get_backtest_report(self, record_id: str) -> Optional[Dict]:
        """获取回测报告详情"""
        return _backtest_history.get(record_id)

    def format_report_response(self, report: BacktestReport) -> BacktestReportResponse:
        """格式化回测报告为响应格式"""
        import pandas as pd

        # 格式化交易记录
        trades = []
        trades_data = []  # 用于指标计算的交易数据
        for t in report.trades:
            trades.append(TradeRecordResponse(
                ts_code=t.ts_code,
                trade_type=t.trade_type,
                shares=t.shares,
                price=float(t.price),
                amount=float(t.amount),
                commission=float(t.commission),
                timestamp=str(t.timestamp) if t.timestamp else None,
                profit=float(t.profit) if t.profit else None,
            ))
            # 构建交易数据字典用于指标计算
            trades_data.append({
                'ts_code': t.ts_code,
                'trade_type': t.trade_type,
                'shares': t.shares,
                'price': float(t.price),
                'amount': float(t.amount),
                'commission': float(t.commission),
                'profit': float(t.profit) if t.profit else None,
                'timestamp': str(t.timestamp) if t.timestamp else None,
            })

        # 格式化每日净值
        daily_values = []
        if not report.daily_values.empty:
            for _, row in report.daily_values.iterrows():
                daily_values.append(DailyValueResponse(
                    date=str(row["date"]),
                    cash=row["cash"],
                    position_value=row["position_value"],
                    total_value=row["total_value"],
                    return_rate=row["return_rate"],
                ))

        # 计算月度收益数据（用于热力图）
        monthly_returns = self._calculate_monthly_returns(report.daily_values)

        # 计算交易统计
        trade_stats = self._calculate_trade_stats(trades)

        # 计算持仓统计
        position_stats = self._calculate_position_stats(trades, report.daily_values)

        # 使用新的绩效指标计算器计算扩展指标
        metrics_calculator = PerformanceMetricsCalculator(risk_free_rate=0.03)
        metrics_result = metrics_calculator.calculate_all_metrics(
            daily_values=report.daily_values,
            trades=trades_data,
            initial_cash=float(report.initial_cash) if hasattr(report, 'initial_cash') else 1000000.0
        )
        metrics_summary = metrics_calculator.get_metrics_summary(metrics_result)

        return BacktestReportResponse(
            total_return=f"{float(report.total_return) * 100:.2f}%",
            annual_return=f"{float(report.annual_return) * 100:.2f}%",
            max_drawdown=f"{float(report.max_drawdown) * 100:.2f}%",
            sharpe_ratio=f"{float(report.sharpe_ratio):.2f}",
            win_rate=f"{float(report.win_rate) * 100:.2f}%",
            total_trades=report.total_trades,
            trades=trades,
            daily_values=daily_values,
            monthly_returns=monthly_returns,
            trade_stats=trade_stats,
            position_stats=position_stats,
            metrics=metrics_summary,  # 新的扩展指标
        )

    def _calculate_monthly_returns(self, daily_values_df) -> List[Dict[str, Any]]:
        """
        计算月度收益率（用于热力图）

        Returns:
            月度收益数据列表，每项包含 year, month, return_rate
        """
        if daily_values_df.empty or len(daily_values_df) < 2:
            return []

        import pandas as pd

        # 复制数据避免修改原数据
        df = daily_values_df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month

        # 按月分组，计算每月收益率
        monthly_data = []

        # 获取所有年份和月份
        for year in sorted(df['year'].unique()):
            year_df = df[df['year'] == year]

            for month in range(1, 13):
                month_df = year_df[year_df['month'] == month]

                if len(month_df) >= 2:
                    # 计算月度收益率：(月末净值 / 月初净值 - 1)
                    start_value = month_df.iloc[0]['total_value']
                    end_value = month_df.iloc[-1]['total_value']
                    monthly_return = (end_value / start_value - 1) if start_value > 0 else 0
                else:
                    monthly_return = 0

                monthly_data.append({
                    'year': year,
                    'month': month,
                    'return_rate': round(monthly_return * 100, 2),  # 百分比形式
                })

        return monthly_data

    def _calculate_trade_stats(self, trades: List[TradeRecordResponse]) -> Dict[str, Any]:
        """
        计算交易统计

        Returns:
            交易统计数据字典
        """
        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': '0.00%',
                'avg_profit': '0.00',
                'avg_loss': '0.00',
                'profit_loss_ratio': '0.00',
                'total_commission': '0.00',
            }

        # 分离盈亏交易（只有卖出交易才有利润数据）
        sell_trades = [t for t in trades if t.trade_type == 'sell' and t.profit is not None]

        if not sell_trades:
            return {
                'total_trades': len(trades),
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': '0.00%',
                'avg_profit': '0.00',
                'avg_loss': '0.00',
                'profit_loss_ratio': '0.00',
                'total_commission': f"{sum(t.commission for t in trades):.2f}",
            }

        winning_trades = [t for t in sell_trades if t.profit > 0]
        losing_trades = [t for t in sell_trades if t.profit <= 0]

        avg_profit = sum(t.profit for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t.profit for t in losing_trades) / len(losing_trades) if losing_trades else 0

        profit_loss_ratio = abs(avg_profit / avg_loss) if avg_loss != 0 else 0

        return {
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': f"{len(winning_trades) / len(sell_trades) * 100:.2f}%" if sell_trades else '0.00%',
            'avg_profit': f"{avg_profit:.2f}",
            'avg_loss': f"{avg_loss:.2f}",
            'profit_loss_ratio': f"{profit_loss_ratio:.2f}",
            'total_commission': f"{sum(t.commission for t in trades):.2f}",
        }

    def _calculate_position_stats(self, trades: List[TradeRecordResponse], daily_values_df) -> Dict[str, Any]:
        """
        计算持仓统计

        Returns:
            持仓统计数据字典
        """
        import pandas as pd

        if daily_values_df.empty:
            return {
                'avg_position_days': '0',
                'max_position_days': 0,
                'min_position_days': 0,
                'position_count': 0,
                'turnover_rate': '0.00%',
            }

        df = daily_values_df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # 计算持仓天数（基于持仓市值 > 0 的天数）
        position_days = len(df[df['position_value'] > 0])
        total_days = len(df)

        # 估算持仓次数（基于买入交易次数）
        buy_count = len([t for t in trades if t.trade_type == 'buy'])

        # 平均持仓天数
        avg_position_days = position_days / buy_count if buy_count > 0 else 0

        # 计算换手率（简化计算：总交易额 / 平均持仓市值）
        total_trade_amount = sum(t.amount for t in trades)
        avg_position_value = df['position_value'].mean()
        turnover_rate = (total_trade_amount / avg_position_value * 100) if avg_position_value > 0 else 0

        return {
            'avg_position_days': f"{avg_position_days:.1f}",
            'max_position_days': position_days,  # 总持仓天数
            'position_count': buy_count,  # 持仓次数
            'turnover_rate': f"{turnover_rate:.2f}%",
        }

    def run_portfolio_backtest(
        self,
        ts_code: str,
        strategies: List[StrategyWeightConfig],
        start_date: date,
        end_date: date,
        initial_cash: Decimal = Decimal("1000000"),
    ) -> tuple:
        """
        运行多策略组合回测

        Args:
            ts_code: 股票代码
            strategies: 策略权重配置列表
            start_date: 开始日期
            end_date: 结束日期
            initial_cash: 初始资金

        Returns:
            (组合回测报告, 策略对比数据)
        """
        # 验证权重和
        total_weight = sum(s.weight for s in strategies)
        if abs(total_weight - 1.0) > 0.01:
            raise ValueError(f"所有策略权重之和必须为 1，当前为 {total_weight:.2f}")

        # 构建策略权重列表
        strategy_weights = []
        for sw_config in strategies:
            if sw_config.strategy_name not in STRATEGY_REGISTRY:
                raise ValueError(f"策略 {sw_config.strategy_name} 不存在")

            strategy_info = STRATEGY_REGISTRY[sw_config.strategy_name]
            strategy_class = strategy_info["class"]

            # 准备策略参数
            strategy_params = {}
            if sw_config.parameters:
                for param in strategy_info["parameters"]:
                    if param["name"] in sw_config.parameters:
                        strategy_params[param["name"]] = sw_config.parameters[param["name"]]

            # 创建策略实例
            strategy = strategy_class(**strategy_params)

            strategy_weights.append(StrategyWeight(
                strategy=strategy,
                weight=Decimal(str(sw_config.weight)),
                name=sw_config.strategy_name,
            ))

        # 获取K线数据
        session = get_session()
        from sqlalchemy import select
        query = select(DailyKline).where(
            DailyKline.ts_code == ts_code,
            DailyKline.trade_date >= start_date,
            DailyKline.trade_date <= end_date,
        ).order_by(DailyKline.trade_date)

        result = session.execute(query)
        klines = result.scalars().all()
        session.close()

        if not klines:
            raise ValueError(f"未找到股票 {ts_code} 在 {start_date} 至 {end_date} 的K线数据")

        # 转换为DataFrame
        import pandas as pd
        data = pd.DataFrame([
            {
                "ts_code": k.ts_code,
                "trade_date": k.trade_date,
                "open": float(k.open) if k.open else None,
                "high": float(k.high) if k.high else None,
                "low": float(k.low) if k.low else None,
                "close": float(k.close) if k.close else None,
                "volume": k.volume,
                "amount": float(k.amount) if k.amount else None,
            }
            for k in klines
        ])

        # 创建组合回测器
        config = PortfolioBacktestConfig(initial_cash=initial_cash)
        backtester = PortfolioBacktester(strategies=strategy_weights, config=config)

        # 运行组合回测
        report = backtester.run(data)

        # 获取策略对比
        comparison_df = backtester.get_strategy_comparison()

        return report, comparison_df