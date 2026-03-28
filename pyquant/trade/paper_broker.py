# -*- coding: utf-8 -*-
"""
模拟交易券商 - Paper Trading Broker

用于模拟真实交易环境，但不实际下单
"""
from datetime import datetime, time
from decimal import Decimal
from typing import List, Dict, Optional
import requests

from .broker import BrokerBase, Order, OrderType, OrderStatus, AccountInfo


class PaperBroker(BrokerBase):
    """
    模拟交易券商

    特点:
    - 使用实时/延迟市场数据
    - 模拟订单撮合
    - 真实的市场规则（T+1、涨跌停等）
    - 不实际下单，用于验证策略

    Args:
        account: 账户号（可选）
        initial_cash: 初始资金
        data_source: 数据源 URL（可选）
    """

    def __init__(
        self,
        account: str = "",
        initial_cash: Decimal = Decimal("1000000"),
        data_source: Optional[str] = None,
    ):
        super().__init__(account, "")
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.frozen_cash = Decimal("0")  # 冻结资金（挂单用）
        self.positions: Dict[str, Dict] = {}
        self.orders: Dict[str, Order] = {}
        self.today_trades: List[Dict] = []
        self._order_counter = 0
        self.data_source = data_source
        self._current_prices: Dict[str, Decimal] = {}

        # A 股交易规则
        self.t_plus_one = True  # T+1 交易
        self.price_limit_ratio = Decimal("0.1")  # 涨跌停限制 10%
        self.board_lot = 100  # 一手 100 股

    def connect(self) -> bool:
        """连接模拟券商"""
        self._connected = True
        self._load_current_prices()
        return True

    def disconnect(self) -> None:
        """断开连接"""
        self._connected = False

    def is_connected(self) -> bool:
        """检查连接状态"""
        return self._connected

    def _load_current_prices(self) -> None:
        """加载当前价格（从数据源或模拟）"""
        # 如果有数据源，从 API 获取
        if self.data_source:
            try:
                # TODO: 实现从数据源获取价格
                pass
            except Exception:
                pass

    def set_current_price(self, ts_code: str, price: Decimal) -> None:
        """设置当前价格（用于回测或模拟）"""
        self._current_prices[ts_code] = price

    def get_current_price(self, ts_code: str) -> Optional[Decimal]:
        """获取当前价格"""
        return self._current_prices.get(ts_code)

    def get_account_info(self) -> AccountInfo:
        """获取账户信息"""
        market_value = Decimal("0")
        for pos in self.positions.values():
            current_price = self._current_prices.get(
                pos["ts_code"],
                pos.get("current_price", pos["cost_price"])
            )
            market_value += Decimal(str(pos["shares"])) * current_price

        return AccountInfo(
            total_asset=self.cash + self.frozen_cash + market_value,
            available_cash=self.cash,
            market_value=market_value,
            positions=list(self.positions.values()),
        )

    def get_positions(self) -> List[Dict]:
        """获取持仓"""
        result = []
        for pos in self.positions.values():
            ts_code = pos["ts_code"]
            current_price = self._current_prices.get(
                ts_code,
                pos.get("current_price", pos["cost_price"])
            )
            # Ensure current_price is Decimal
            current_price = Decimal(str(current_price))
            cost_price = Decimal(str(pos["cost_price"]))
            shares = Decimal(str(pos["shares"]))

            market_value = shares * current_price
            profit = market_value - shares * cost_price
            profit_ratio = profit / (shares * cost_price) * 100

            result.append({
                **pos,
                "current_price": float(current_price),
                "market_value": float(market_value),
                "profit": float(profit),
                "profit_ratio": float(profit_ratio),
            })
        return result

    def submit_order(self, order: Order) -> Order:
        """
        提交订单

        模拟订单撮合流程:
        1. 验证订单合法性
        2. 检查资金/持仓
        3. 模拟撮合成交
        """
        if not self._connected:
            order.status = OrderStatus.REJECTED
            order.message = "未连接"
            return order

        # 验证订单
        validation_result = self._validate_order(order)
        if not validation_result[0]:
            order.status = OrderStatus.REJECTED
            order.message = validation_result[1]
            return order

        # 生成订单 ID
        self._order_counter += 1
        order.order_id = f"PAPER{self._order_counter:06d}"
        order.status = OrderStatus.SUBMITTED
        order.create_time = datetime.now()
        order.update_time = datetime.now()

        # 市价单立即成交
        if order.order_type == OrderType.MARKET:
            return self._execute_order(order)

        # 限价单进入订单簿（简化处理：如果价格合适立即成交）
        current_price = self._current_prices.get(order.ts_code)
        if current_price:
            if order.direction == "buy" and order.price and order.price >= current_price:
                return self._execute_order(order, current_price)
            elif order.direction == "sell" and order.price and order.price <= current_price:
                return self._execute_order(order, current_price)

        # 否则挂单等待
        self.frozen_cash += order.price * order.shares if order.price else Decimal("0")
        self.orders[order.order_id] = order
        return order

    def _validate_order(self, order: Order) -> tuple:
        """
        验证订单合法性

        Returns:
            (是否合法，错误消息)
        """
        # 检查是否是整数手
        if order.shares % self.board_lot != 0:
            return (False, f"委托数量必须是{self.board_lot}的整数倍")

        # 检查价格限制
        current_price = self._current_prices.get(order.ts_code)
        if current_price and order.price:
            limit_high = current_price * (1 + self.price_limit_ratio)
            limit_low = current_price * (1 - self.price_limit_ratio)
            if order.price > limit_high or order.price < limit_low:
                return (False, "委托价格超出涨跌停限制")

        # 检查资金/持仓
        if order.direction == "buy":
            required_cash = order.price * order.shares if order.price else Decimal("0")
            if required_cash > self.cash:
                return (False, "可用资金不足")
        else:
            if order.ts_code not in self.positions:
                return (False, "无持仓")
            pos = self.positions[order.ts_code]
            if pos["shares"] < order.shares:
                return (False, "可用持仓不足")
            # T+1 检查
            if self.t_plus_one and pos.get("today_bought", False):
                return (False, "今日买入的份额不可卖出（T+1）")

        return (True, "")

    def _execute_order(self, order: Order, exec_price: Optional[Decimal] = None) -> Order:
        """
        执行订单（模拟成交）

        Args:
            order: 订单
            exec_price: 成交价格（可选，默认使用订单价格）
        """
        # 确定成交价格
        if exec_price is None:
            exec_price = order.price or self._current_prices.get(order.ts_code, Decimal("0"))

        if exec_price <= 0:
            order.status = OrderStatus.REJECTED
            order.message = "无法确定成交价格"
            return order

        cost = exec_price * Decimal(str(order.shares))

        # 更新持仓和资金
        if order.direction == "buy":
            self.cash -= cost
            if order.ts_code in self.positions:
                pos = self.positions[order.ts_code]
                total_shares = pos["shares"] + order.shares
                total_cost = pos["cost_price"] * Decimal(str(pos["shares"])) + cost
                pos["shares"] = total_shares
                pos["cost_price"] = total_cost / Decimal(str(total_shares))
            else:
                self.positions[order.ts_code] = {
                    "ts_code": order.ts_code,
                    "shares": order.shares,
                    "cost_price": float(cost / Decimal(str(order.shares))),
                    "current_price": float(exec_price),
                    "today_bought": True,  # 标记为今日买入
                }
        else:
            income = exec_price * Decimal(str(order.shares))
            self.cash += income
            pos = self.positions[order.ts_code]
            pos["shares"] -= order.shares
            if pos["shares"] == 0:
                del self.positions[order.ts_code]

        # 更新订单状态
        order.status = OrderStatus.FILLED
        order.filled_shares = order.shares
        order.filled_price = exec_price
        order.update_time = datetime.now()

        # 记录成交
        self.today_trades.append({
            "order_id": order.order_id,
            "ts_code": order.ts_code,
            "direction": order.direction,
            "shares": order.filled_shares,
            "price": float(exec_price),
            "time": str(order.update_time),
            "amount": float(cost if order.direction == "buy" else income),
        })

        self.orders[order.order_id] = order
        return order

    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        if order_id in self.orders:
            order = self.orders[order_id]
            if order.status == OrderStatus.SUBMITTED:
                order.status = OrderStatus.CANCELLED
                order.update_time = datetime.now()
                # 解冻资金
                if order.price:
                    self.frozen_cash -= order.price * order.shares
                return True
        return False

    def query_order(self, order_id: str) -> Optional[Order]:
        """查询订单"""
        return self.orders.get(order_id)

    def get_today_trades(self) -> List[Dict]:
        """获取当日成交"""
        return self.today_trades.copy()

    def get_pending_orders(self) -> List[Order]:
        """获取未完成订单"""
        return [
            o for o in self.orders.values()
            if o.status == OrderStatus.SUBMITTED
        ]

    def reset_today(self) -> None:
        """
        重置今日状态（每日收盘后调用）

        - 清除今日成交记录
        - 清除今日买入标记
        - 取消所有挂单
        """
        self.today_trades.clear()
        for pos in self.positions.values():
            pos["today_bought"] = False

        # 取消所有挂单
        for order in list(self.orders.values()):
            if order.status == OrderStatus.SUBMITTED:
                self.cancel_order(order.order_id)

    def update_prices(self, prices: Dict[str, Decimal]) -> None:
        """
        批量更新价格

        Args:
            prices: {ts_code: price} 字典
        """
        self._current_prices.update(prices)
        # 更新持仓的当前价格
        for ts_code, price in prices.items():
            if ts_code in self.positions:
                self.positions[ts_code]["current_price"] = float(price)
