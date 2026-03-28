# -*- coding: utf-8 -*-
"""
通用 HTTP 券商基类

为各种提供 HTTP API 的券商/交易系统提供统一的接入框架
"""
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
import hashlib
import hmac
import time
import requests

from .broker import BrokerBase, Order, OrderType, OrderStatus, AccountInfo


class HTTPBrokerBase(BrokerBase, ABC):
    """
    HTTP 券商基类

    适用于提供 REST API 的券商/交易系统
    """

    def __init__(
        self,
        account: str,
        api_key: str,
        api_secret: str,
        base_url: str,
        timeout: int = 10,
    ):
        """
        初始化 HTTP 券商

        Args:
            account: 账户号
            api_key: API Key
            api_secret: API Secret
            base_url: API 基础 URL
            timeout: 请求超时时间（秒）
        """
        super().__init__(account, api_secret)
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.timeout = timeout
        self._session = requests.Session()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        发送 HTTP 请求

        Args:
            method: HTTP 方法
            path: API 路径
            params: URL 参数
            data: 请求体数据
            signed: 是否需要签名

        Returns:
            响应数据

        Raises:
            Exception: 请求失败时抛出异常
        """
        url = f"{self.base_url}{path}"

        if signed:
            timestamp = int(time.time() * 1000)
            signature = self._generate_signature(params, data, timestamp)
            if params is None:
                params = {}
            params.update({
                "api_key": self.api_key,
                "timestamp": timestamp,
                "sign": signature,
            })

        response = self._session.request(
            method=method,
            url=url,
            params=params,
            json=data,
            timeout=self.timeout,
        )

        result = response.json()

        if response.status_code != 200:
            raise Exception(f"HTTP 错误：{response.status_code}, {result}")

        # 检查业务错误
        if self._check_error(result):
            raise Exception(f"API 错误：{result}")

        return result

    def _generate_signature(
        self,
        params: Optional[Dict],
        data: Optional[Dict],
        timestamp: int,
    ) -> str:
        """
        生成 API 签名

        Args:
            params: URL 参数
            data: 请求体数据
            timestamp: 时间戳

        Returns:
            签名结果
        """
        # 收集所有参数
        all_params = {}
        if params:
            all_params.update(params)
        if data:
            all_params.update(data)
        all_params["timestamp"] = timestamp

        # 按 key 排序
        sorted_params = sorted(all_params.items(), key=lambda x: x[0])

        # 构建签名字符串
        sign_string = "&".join(f"{k}={v}" for k, v in sorted_params)
        sign_string += f"&secret_key={self.api_secret}"

        # SHA256 签名
        signature = hashlib.sha256(sign_string.encode()).hexdigest()
        return signature

    @abstractmethod
    def _check_error(self, result: Dict) -> bool:
        """
        检查响应是否包含错误

        Args:
            result: 响应数据

        Returns:
            是否包含错误
        """
        pass

    @abstractmethod
    def connect(self) -> bool:
        """连接券商 API"""
        pass

    def disconnect(self) -> None:
        """断开连接"""
        self._connected = False
        self._session.close()

    def is_connected(self) -> bool:
        """检查连接状态"""
        if not self._connected:
            return False
        try:
            # 尝试请求测试接口
            self._test_connection()
            return True
        except Exception:
            return False

    @abstractmethod
    def _test_connection(self) -> bool:
        """测试连接"""
        pass

    @abstractmethod
    def get_account_info(self) -> AccountInfo:
        """获取账户信息"""
        pass

    @abstractmethod
    def get_positions(self) -> List[Dict]:
        """获取持仓"""
        pass

    @abstractmethod
    def submit_order(self, order: Order) -> Order:
        """提交订单"""
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        pass

    @abstractmethod
    def query_order(self, order_id: str) -> Optional[Order]:
        """查询订单"""
        pass

    @abstractmethod
    def get_today_trades(self) -> List[Dict]:
        """获取当日成交"""
        pass


class XtBroker(HTTPBrokerBase):
    """
    迅投 XtQuant 量化交易接口

    迅投提供 Python SDK 和本地 HTTP API
    文档：https://docs.xuntou.net/
    """

    def __init__(
        self,
        account: str,
        base_url: str = "http://localhost:8888",
        api_key: str = "",
        api_secret: str = "",
    ):
        super().__init__(
            account=account,
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
        )
        self._account_id = None

    def _check_error(self, result: Dict) -> bool:
        return result.get("error") is not None

    def _test_connection(self) -> bool:
        result = self._request("GET", "/api/status", signed=False)
        return result.get("status") == "ok"

    def connect(self) -> bool:
        """连接迅投"""
        try:
            result = self._request("GET", "/api/account")
            self._account_id = result.get("account_id")
            self._connected = True
            return True
        except Exception as e:
            print(f"连接迅投失败：{e}")
            self._connected = False
            return False

    def get_account_info(self) -> AccountInfo:
        """获取账户信息"""
        result = self._request("GET", "/api/asset")
        return AccountInfo(
            total_asset=Decimal(str(result["total_asset"])),
            available_cash=Decimal(str(result["available_cash"])),
            market_value=Decimal(str(result["market_value"])),
            positions=[],  # 需要从 get_positions 获取
        )

    def get_positions(self) -> List[Dict]:
        """获取持仓"""
        result = self._request("GET", "/api/positions")
        positions = []
        for pos in result.get("positions", []):
            positions.append({
                "ts_code": pos["stock_code"],
                "shares": pos["volume"],
                "cost_price": Decimal(str(pos["cost_price"])),
                "current_price": Decimal(str(pos["current_price"])),
                "market_value": Decimal(str(pos["market_value"])),
            })
        return positions

    def submit_order(self, order: Order) -> Order:
        """提交订单"""
        data = {
            "stock_code": order.ts_code,
            "order_type": "market" if order.order_type == OrderType.MARKET else "limit",
            "direction": order.direction,
            "volume": order.shares,
        }
        if order.price:
            data["price"] = float(order.price)

        result = self._request("POST", "/api/order", data=data)

        order.order_id = result.get("order_id")
        order.status = OrderStatus.SUBMITTED
        order.update_time = datetime.now()
        return order

    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        result = self._request("POST", "/api/cancel", data={"order_id": order_id})
        return result.get("success", False)

    def query_order(self, order_id: str) -> Optional[Order]:
        """查询订单"""
        result = self._request("GET", f"/api/order/{order_id}")
        if not result:
            return None

        order = Order(
            ts_code=result["stock_code"],
            direction=result["direction"],
            shares=result["volume"],
            order_id=result["order_id"],
        )
        order.status = OrderStatus(result["status"])
        order.filled_shares = result.get("filled_volume", 0)
        return order

    def get_today_trades(self) -> List[Dict]:
        """获取当日成交"""
        result = self._request("GET", "/api/trades")
        return result.get("trades", [])


class QMTBroker(HTTPBrokerBase):
    """
    迅投 QMT 量化交易终端接口

    QMT 是迅投推出的专业量化交易终端
    """

    def __init__(
        self,
        account: str,
        base_url: str = "http://localhost:9000",
        api_key: str = "",
        api_secret: str = "",
    ):
        super().__init__(
            account=account,
            api_key=api_key,
            api_secret=api_secret,
            base_url=base_url,
        )

    def _check_error(self, result: Dict) -> bool:
        return result.get("ret") != 0

    def _test_connection(self) -> bool:
        result = self._request("GET", "/heartbeat", signed=False)
        return result.get("ret") == 0

    def connect(self) -> bool:
        """连接 QMT"""
        try:
            result = self._request("POST", "/api/v1/account/get_account")
            self._connected = True
            return True
        except Exception as e:
            print(f"连接 QMT 失败：{e}")
            self._connected = False
            return False

    def get_account_info(self) -> AccountInfo:
        result = self._request("POST", "/api/v1/account/get_fund")
        data = result.get("data", {})
        return AccountInfo(
            total_asset=Decimal(str(data.get("fund_asset", 0))),
            available_cash=Decimal(str(data.get("enable_balance", 0))),
            market_value=Decimal(str(data.get("market_value", 0))),
            positions=[],
        )

    def get_positions(self) -> List[Dict]:
        result = self._request("POST", "/api/v1/account/get_position")
        positions = []
        for pos in result.get("data", []):
            positions.append({
                "ts_code": pos.get("stock_code", ""),
                "shares": pos.get("current_volume", 0),
                "cost_price": Decimal(str(pos.get("cost_price", 0))),
                "current_price": Decimal(str(pos.get("last_price", 0))),
            })
        return positions

    def submit_order(self, order: Order) -> Order:
        data = {
            "stock_code": order.ts_code,
            "order_type": 1 if order.order_type == OrderType.MARKET else 2,
            "report_type": 1 if order.direction == "buy" else 2,
            "order_volume": order.shares,
        }
        if order.price:
            data["order_price"] = float(order.price)

        result = self._request("POST", "/api/v1/trade/order", data=data)

        if result.get("ret") == 0:
            order.order_id = result.get("data", {}).get("order_id")
            order.status = OrderStatus.SUBMITTED
        else:
            order.status = OrderStatus.REJECTED
            order.message = result.get("msg", "未知错误")

        order.update_time = datetime.now()
        return order

    def cancel_order(self, order_id: str) -> bool:
        result = self._request("POST", "/api/v1/trade/cancel", data={"order_id": order_id})
        return result.get("ret") == 0

    def query_order(self, order_id: str) -> Optional[Order]:
        result = self._request("POST", "/api/v1/query/order", data={"order_id": order_id})
        if not result.get("data"):
            return None
        data = result["data"]
        order = Order(
            ts_code=data["stock_code"],
            direction="buy" if data["report_type"] == 1 else "sell",
            shares=data["order_volume"],
            order_id=order_id,
        )
        order.status = OrderStatus(data["status"])
        return order

    def get_today_trades(self) -> List[Dict]:
        result = self._request("POST", "/api/v1/query/trade")
        return result.get("data", [])
