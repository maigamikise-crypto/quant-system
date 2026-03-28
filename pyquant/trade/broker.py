# -*- coding: utf-8 -*-
"""
券商接口基类
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, List, Dict


class OrderType(Enum):
    """订单类型"""
    MARKET = "market"  # 市价单
    LIMIT = "limit"    # 限价单


class OrderStatus(Enum):
    """订单状态"""
    PENDING = "pending"      # 待提交
    SUBMITTED = "submitted"  # 已提交
    FILLED = "filled"        # 已成交
    CANCELLED = "cancelled"  # 已取消
    REJECTED = "rejected"    # 已拒绝


@dataclass
class Order:
    """订单"""
    ts_code: str
    direction: str  # buy/sell
    shares: int
    order_type: OrderType = OrderType.MARKET
    price: Optional[Decimal] = None  # 限价单价格
    order_id: Optional[str] = None
    status: OrderStatus = OrderStatus.PENDING
    filled_shares: int = 0
    filled_price: Optional[Decimal] = None
    create_time: datetime = None
    update_time: datetime = None
    message: str = ""

    def __post_init__(self):
        if self.create_time is None:
            self.create_time = datetime.now()
        if self.update_time is None:
            self.update_time = datetime.now()


@dataclass
class AccountInfo:
    """账户信息"""
    total_asset: Decimal
    available_cash: Decimal
    market_value: Decimal
    positions: List[Dict]


class BrokerBase(ABC):
    """
    券商接口基类

    各券商适配器需要继承此类并实现所有抽象方法
    """

    def __init__(self, account: str = "", password: str = ""):
        """
        初始化券商接口

        Args:
            account: 账户号
            password: 密码
        """
        self.account = account
        self.password = password
        self._connected = False

    @abstractmethod
    def connect(self) -> bool:
        """
        连接券商

        Returns:
            是否连接成功
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """断开连接"""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """
        检查连接状态

        Returns:
            是否已连接
        """
        return self._connected

    @abstractmethod
    def get_account_info(self) -> AccountInfo:
        """
        获取账户信息

        Returns:
            账户信息
        """
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict]:
        """
        获取持仓

        Returns:
            持仓列表
        """
        pass

    @abstractmethod
    def submit_order(self, order: Order) -> Order:
        """
        提交订单

        Args:
            order: 订单

        Returns:
            提交后的订单
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """
        撤单

        Args:
            order_id: 订单ID

        Returns:
            是否成功
        """
        pass

    @abstractmethod
    def query_order(self, order_id: str) -> Optional[Order]:
        """
        查询订单

        Args:
            order_id: 订单ID

        Returns:
            订单信息
        """
        pass

    @abstractmethod
    def get_today_trades(self) -> List[Dict]:
        """
        获取当日成交

        Returns:
            成交记录列表
        """
        pass

    def buy_market(self, ts_code: str, shares: int) -> Order:
        """
        市价买入

        Args:
            ts_code: 股票代码
            shares: 股数

        Returns:
            订单
        """
        order = Order(
            ts_code=ts_code,
            direction="buy",
            shares=shares,
            order_type=OrderType.MARKET,
        )
        return self.submit_order(order)

    def sell_market(self, ts_code: str, shares: int) -> Order:
        """
        市价卖出

        Args:
            ts_code: 股票代码
            shares: 股数

        Returns:
            订单
        """
        order = Order(
            ts_code=ts_code,
            direction="sell",
            shares=shares,
            order_type=OrderType.MARKET,
        )
        return self.submit_order(order)

    def buy_limit(self, ts_code: str, shares: int, price: Decimal) -> Order:
        """
        限价买入

        Args:
            ts_code: 股票代码
            shares: 股数
            price: 价格

        Returns:
            订单
        """
        order = Order(
            ts_code=ts_code,
            direction="buy",
            shares=shares,
            order_type=OrderType.LIMIT,
            price=price,
        )
        return self.submit_order(order)

    def sell_limit(self, ts_code: str, shares: int, price: Decimal) -> Order:
        """
        限价卖出

        Args:
            ts_code: 股票代码
            shares: 股数
            price: 价格

        Returns:
            订单
        """
        order = Order(
            ts_code=ts_code,
            direction="sell",
            shares=shares,
            order_type=OrderType.LIMIT,
            price=price,
        )
        return self.submit_order(order)


class MockBroker(BrokerBase):
    """
    模拟券商

    用于测试和模拟交易
    """

    def __init__(self, initial_cash: Decimal = Decimal("1000000")):
        super().__init__("mock", "mock")
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: Dict[str, Dict] = {}
        self.orders: Dict[str, Order] = {}
        self._order_counter = 0

    def connect(self) -> bool:
        self._connected = True
        return True

    def disconnect(self) -> None:
        self._connected = False

    def is_connected(self) -> bool:
        return self._connected

    def get_account_info(self) -> AccountInfo:
        market_value = sum(
            p["shares"] * p.get("current_price", p["cost_price"])
            for p in self.positions.values()
        )
        return AccountInfo(
            total_asset=self.cash + market_value,
            available_cash=self.cash,
            market_value=market_value,
            positions=list(self.positions.values()),
        )

    def get_positions(self) -> List[Dict]:
        return list(self.positions.values())

    def submit_order(self, order: Order) -> Order:
        if not self._connected:
            order.status = OrderStatus.REJECTED
            order.message = "未连接"
            return order

        # 生成订单ID
        self._order_counter += 1
        order.order_id = f"MOCK{self._order_counter:06d}"
        order.status = OrderStatus.SUBMITTED
        order.update_time = datetime.now()

        # 模拟成交
        order.status = OrderStatus.FILLED
        order.filled_shares = order.shares
        order.update_time = datetime.now()

        # 更新持仓和资金
        if order.direction == "buy":
            cost = order.filled_price * order.shares if order.filled_price else Decimal("0")
            if cost > self.cash:
                order.status = OrderStatus.REJECTED
                order.message = "资金不足"
                return order

            self.cash -= cost
            if order.ts_code in self.positions:
                pos = self.positions[order.ts_code]
                total_shares = pos["shares"] + order.shares
                total_cost = pos["cost_price"] * pos["shares"] + cost
                pos["shares"] = total_shares
                pos["cost_price"] = total_cost / total_shares
            else:
                self.positions[order.ts_code] = {
                    "ts_code": order.ts_code,
                    "shares": order.shares,
                    "cost_price": cost / order.shares,
                    "current_price": cost / order.shares,
                }
        else:
            if order.ts_code not in self.positions:
                order.status = OrderStatus.REJECTED
                order.message = "无持仓"
                return order

            pos = self.positions[order.ts_code]
            if pos["shares"] < order.shares:
                order.status = OrderStatus.REJECTED
                order.message = "持仓不足"
                return order

            income = order.filled_price * order.shares if order.filled_price else Decimal("0")
            self.cash += income
            pos["shares"] -= order.shares
            if pos["shares"] == 0:
                del self.positions[order.ts_code]

        self.orders[order.order_id] = order
        return order

    def cancel_order(self, order_id: str) -> bool:
        if order_id in self.orders:
            order = self.orders[order_id]
            if order.status == OrderStatus.SUBMITTED:
                order.status = OrderStatus.CANCELLED
                return True
        return False

    def query_order(self, order_id: str) -> Optional[Order]:
        return self.orders.get(order_id)

    def get_today_trades(self) -> List[Dict]:
        return [
            {
                "order_id": o.order_id,
                "ts_code": o.ts_code,
                "direction": o.direction,
                "shares": o.filled_shares,
                "price": float(o.filled_price) if o.filled_price else None,
                "time": str(o.update_time),
            }
            for o in self.orders.values()
            if o.status == OrderStatus.FILLED
        ]

    def set_current_price(self, ts_code: str, price: Decimal) -> None:
        """设置当前价格（用于模拟）"""
        if ts_code in self.positions:
            self.positions[ts_code]["current_price"] = price