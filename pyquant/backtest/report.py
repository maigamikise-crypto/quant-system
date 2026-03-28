# -*- coding: utf-8 -*-
"""
回测报告模块
"""
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Dict
import pandas as pd


@dataclass
class TradeRecord:
    """交易记录"""
    ts_code: str
    trade_type: str  # buy/sell
    shares: int
    price: Decimal
    amount: Decimal
    commission: Decimal
    timestamp: Optional[date] = None
    profit: Optional[Decimal] = None

    def to_dict(self) -> Dict:
        return {
            "ts_code": self.ts_code,
            "trade_type": self.trade_type,
            "shares": self.shares,
            "price": float(self.price),
            "amount": float(self.amount),
            "commission": float(self.commission),
            "timestamp": str(self.timestamp) if self.timestamp else None,
            "profit": float(self.profit) if self.profit else None,
        }


@dataclass
class BacktestReport:
    """回测报告"""
    total_return: Decimal
    annual_return: Decimal
    max_drawdown: Decimal
    sharpe_ratio: Decimal
    win_rate: Decimal
    total_trades: int
    trades: List[TradeRecord] = field(default_factory=list)
    daily_values: pd.DataFrame = field(default_factory=pd.DataFrame)

    def summary(self) -> Dict:
        """
        报告摘要

        Returns:
            摘要信息字典
        """
        return {
            "total_return": f"{float(self.total_return) * 100:.2f}%",
            "annual_return": f"{float(self.annual_return) * 100:.2f}%",
            "max_drawdown": f"{float(self.max_drawdown) * 100:.2f}%",
            "sharpe_ratio": f"{float(self.sharpe_ratio):.2f}",
            "win_rate": f"{float(self.win_rate) * 100:.2f}%",
            "total_trades": self.total_trades,
        }

    def print_summary(self) -> None:
        """打印报告摘要"""
        summary = self.summary()
        print("\n" + "=" * 50)
        print("回测报告")
        print("=" * 50)
        print(f"总收益率:     {summary['total_return']}")
        print(f"年化收益率:   {summary['annual_return']}")
        print(f"最大回撤:     {summary['max_drawdown']}")
        print(f"夏普比率:     {summary['sharpe_ratio']}")
        print(f"胜率:         {summary['win_rate']}")
        print(f"交易次数:     {summary['total_trades']}")
        print("=" * 50 + "\n")

    def get_trade_dataframe(self) -> pd.DataFrame:
        """
        获取交易记录DataFrame

        Returns:
            交易记录表
        """
        if not self.trades:
            return pd.DataFrame()

        records = [t.to_dict() for t in self.trades]
        return pd.DataFrame(records)

    def save_to_csv(self, path: str) -> None:
        """
        保存报告到CSV

        Args:
            path: 文件路径
        """
        # 保存每日净值
        if not self.daily_values.empty:
            self.daily_values.to_csv(f"{path}_daily.csv", index=False)

        # 保存交易记录
        trades_df = self.get_trade_dataframe()
        if not trades_df.empty:
            trades_df.to_csv(f"{path}_trades.csv", index=False)

        # 保存摘要
        summary = self.summary()
        with open(f"{path}_summary.txt", "w", encoding="utf-8") as f:
            f.write("回测报告摘要\n")
            f.write("=" * 50 + "\n")
            for key, value in summary.items():
                f.write(f"{key}: {value}\n")

    def plot_returns(self, save_path: Optional[str] = None) -> None:
        """
        绘制收益曲线

        Args:
            save_path: 图片保存路径
        """
        try:
            import matplotlib.pyplot as plt
            import matplotlib.dates as mdates

            if self.daily_values.empty:
                print("无数据可绘制")
                return

            fig, axes = plt.subplots(2, 1, figsize=(12, 8))

            # 收益曲线
            ax1 = axes[0]
            ax1.plot(
                self.daily_values["date"],
                self.daily_values["total_value"],
                label="总资产",
                color="blue",
            )
            ax1.axhline(
                y=float(self.daily_values["total_value"].iloc[0]),
                color="gray",
                linestyle="--",
                label="初始资金",
            )
            ax1.set_title("资产曲线")
            ax1.set_xlabel("日期")
            ax1.set_ylabel("资产")
            ax1.legend()
            ax1.grid(True)

            # 回撤曲线
            ax2 = axes[1]
            cummax = self.daily_values["total_value"].cummax()
            drawdown = (cummax - self.daily_values["total_value"]) / cummax
            ax2.fill_between(
                self.daily_values["date"],
                drawdown,
                0,
                color="red",
                alpha=0.3,
            )
            ax2.set_title("回撤曲线")
            ax2.set_xlabel("日期")
            ax2.set_ylabel("回撤")
            ax2.grid(True)

            plt.tight_layout()

            if save_path:
                plt.savefig(save_path)
                print(f"图表已保存到: {save_path}")
            else:
                plt.show()

        except ImportError:
            print("matplotlib未安装，无法绘制图表")