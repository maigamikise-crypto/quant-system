# -*- coding: utf-8 -*-
"""
Trading router
"""
from typing import Optional
from decimal import Decimal
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query

from backend.schemas.trading import (
    OrderRequest,
    OrderResponse,
    PositionResponse,
    AccountResponse,
    TradeResponse,
    PositionListResponse,
    OrderListResponse,
    TradeListResponse,
    BrokerTypeResponse,
    TradingSettingsRequest,
    TradingSettingsResponse,
)
from pyquant.trade.persistent_broker import PersistentPaperBroker
from pyquant.trade.broker import OrderType, OrderStatus, Order, BrokerBase
from pyquant.trade.broker_factory import BrokerFactory

router = APIRouter(prefix="/trade", tags=["trading"])

# 全局 broker 实例
_broker: Optional[BrokerBase] = None
_current_broker_type: str = "persistent_paper"


def get_paper_broker() -> PersistentPaperBroker:
    """获取 PersistentPaperBroker 实例（兼容旧代码）"""
    global _broker
    if _broker is None or not isinstance(_broker, PersistentPaperBroker):
        _broker = PersistentPaperBroker(initial_cash=Decimal("1000000"))
        _broker.connect()
    return _broker


def get_broker() -> BrokerBase:
    """获取当前 Broker 实例"""
    global _broker
    if _broker is None:
        _broker = PersistentPaperBroker(initial_cash=Decimal("1000000"))
        _broker.connect()
    return _broker


def set_broker(broker: BrokerBase) -> None:
    """设置 Broker 实例"""
    global _broker
    _broker = broker


@router.post("/order", response_model=OrderResponse, summary="下单")
async def place_order(request: OrderRequest):
    """
    提交交易订单

    - **ts_code**: 股票代码（如 000001.SZ）
    - **direction**: 方向（buy/sell）
    - **order_type**: 订单类型（market/limit）
    - **price**: 价格（限价单必需）
    - **volume**: 数量（股，必须是100的倍数）
    """
    broker = get_paper_broker()

    # 转换订单类型
    order_type = OrderType.LIMIT if request.order_type == "limit" else OrderType.MARKET

    # 创建订单
    order = Order(
        ts_code=request.ts_code,
        direction=request.direction,
        shares=request.volume,
        order_type=order_type,
        price=Decimal(str(request.price)) if request.price else None,
    )

    # 提交订单
    result = broker.submit_order(order)

    return OrderResponse(
        order_id=result.order_id or "",
        ts_code=result.ts_code,
        direction=result.direction,
        order_type=result.order_type.value,
        price=float(result.price) if result.price else 0.0,
        volume=result.shares,
        filled_volume=result.filled_shares,
        filled_price=float(result.filled_price) if result.filled_price else 0.0,
        status=result.status.value,
        message=result.message,
        created_at=str(result.create_time) if result.create_time else "",
        updated_at=str(result.update_time) if result.update_time else "",
    )


@router.delete("/order/{order_id}", summary="撤单")
async def cancel_order(order_id: str):
    """
    撤销未成交的订单

    - **order_id**: 订单ID
    """
    broker = get_paper_broker()
    success = broker.cancel_order(order_id)

    if not success:
        raise HTTPException(status_code=400, detail="撤单失败，订单不存在或已成交")

    return {"success": True, "message": "撤单成功"}


@router.get("/order/{order_id}", response_model=OrderResponse, summary="查询订单")
async def query_order(order_id: str):
    """
    查询订单详情

    - **order_id**: 订单ID
    """
    broker = get_paper_broker()
    order = broker.query_order(order_id)

    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    return OrderResponse(
        order_id=order.order_id or "",
        ts_code=order.ts_code,
        direction=order.direction,
        order_type=order.order_type.value,
        price=float(order.price) if order.price else 0.0,
        volume=order.shares,
        filled_volume=order.filled_shares,
        filled_price=float(order.filled_price) if order.filled_price else 0.0,
        status=order.status.value,
        message=order.message,
        created_at=str(order.create_time) if order.create_time else "",
        updated_at=str(order.update_time) if order.update_time else "",
    )


@router.get("/orders", response_model=OrderListResponse, summary="获取订单列表")
async def get_orders(
    status: Optional[str] = Query(None, description="订单状态过滤"),
    limit: int = Query(50, ge=1, le=100),
):
    """
    获取订单列表

    - **status**: 状态过滤（pending/submitted/filled/cancelled/rejected）
    - **limit**: 返回数量
    """
    broker = get_paper_broker()
    orders = list(broker.orders.values())

    # 状态过滤
    if status:
        orders = [o for o in orders if o.status.value == status]

    # 按时间倒序
    orders.sort(key=lambda x: x.create_time or "", reverse=True)
    orders = orders[:limit]

    return OrderListResponse(
        orders=[
            OrderResponse(
                order_id=o.order_id or "",
                ts_code=o.ts_code,
                direction=o.direction,
                order_type=o.order_type.value,
                price=float(o.price) if o.price else 0.0,
                volume=o.shares,
                filled_volume=o.filled_shares,
                filled_price=float(o.filled_price) if o.filled_price else 0.0,
                status=o.status.value,
                message=o.message,
                created_at=str(o.create_time) if o.create_time else "",
                updated_at=str(o.update_time) if o.update_time else "",
            )
            for o in orders
        ],
        total=len(orders),
    )


@router.get("/positions", response_model=PositionListResponse, summary="获取持仓")
async def get_positions():
    """
    获取当前持仓列表
    """
    broker = get_paper_broker()
    positions = broker.get_positions()

    # 计算总盈亏 - ensure all values are float
    total_profit = sum(float(p.get("profit", 0)) for p in positions)
    total_cost = sum(
        float(p.get("shares", 0)) * float(p.get("cost_price", 0)) for p in positions
    )
    total_market_value = sum(float(p.get("market_value", 0)) for p in positions)
    total_profit_pct = (total_profit / total_cost * 100) if total_cost > 0 else 0.0

    return PositionListResponse(
        positions=[
            PositionResponse(
                ts_code=p["ts_code"],
                name=p.get("name"),
                volume=int(p["shares"]),
                available_volume=int(p.get("available_shares", p["shares"])),
                avg_cost=float(p["cost_price"]),
                current_price=float(p.get("current_price", p["cost_price"])),
                market_value=float(p.get("market_value", 0)),
                profit=float(p.get("profit", 0)),
                profit_pct=float(p.get("profit_ratio", 0)),
            )
            for p in positions
        ],
        total_profit=total_profit,
        total_profit_pct=total_profit_pct,
    )


@router.get("/account", response_model=AccountResponse, summary="获取账户资金")
async def get_account():
    """
    获取账户资金信息
    """
    broker = get_paper_broker()
    account = broker.get_account_info()

    return AccountResponse(
        total_asset=float(account.total_asset),
        cash=float(account.available_cash),
        market_value=float(account.market_value),
        frozen_cash=float(broker.frozen_cash),
        available_cash=float(account.available_cash) - float(broker.frozen_cash),
    )


@router.get("/trades", response_model=TradeListResponse, summary="获取当日成交")
async def get_trades(limit: int = Query(50, ge=1, le=100)):
    """
    获取当日成交记录

    - **limit**: 返回数量
    """
    broker = get_paper_broker()
    trades = broker.get_today_trades()
    trades = trades[:limit]

    return TradeListResponse(
        trades=[
            TradeResponse(
                order_id=t["order_id"],
                ts_code=t["ts_code"],
                direction=t["direction"],
                volume=t["shares"],
                price=t["price"],
                amount=t.get("amount", t["price"] * t["shares"]),
                time=t["time"],
            )
            for t in trades
        ],
        total=len(trades),
    )


@router.post("/price/update", summary="更新价格（模拟用）")
async def update_price(ts_code: str, price: float):
    """
    更新股票当前价格（仅用于模拟交易测试）

    - **ts_code**: 股票代码
    - **price**: 当前价格
    """
    broker = get_paper_broker()
    broker.set_current_price(ts_code, Decimal(str(price)))
    return {"success": True, "message": f"{ts_code} 价格已更新为 {price}"}


@router.post("/reset", summary="重置模拟账户")
async def reset_account(initial_cash: float = 1000000):
    """
    重置模拟账户（清空持仓和订单）

    - **initial_cash**: 初始资金
    """
    global _paper_broker
    if _paper_broker is None:
        _paper_broker = PersistentPaperBroker(initial_cash=Decimal(str(initial_cash)))
        _paper_broker.connect()
    else:
        _paper_broker.reset_account(Decimal(str(initial_cash)))
    return {"success": True, "message": f"账户已重置，初始资金 {initial_cash}"}


@router.get("/history/trades", summary="获取历史成交")
async def get_trade_history(
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
    limit: int = Query(100, ge=1, le=500, description="返回数量"),
):
    """
    获取历史成交记录

    - **start_date**: 开始日期
    - **end_date**: 结束日期
    - **limit**: 返回数量
    """
    broker = get_paper_broker()

    start_dt = None
    end_dt = None
    if start_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    if end_date:
        end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)

    trades = broker.get_trade_history(start_dt, end_dt, limit)

    return TradeListResponse(
        trades=[
            TradeResponse(
                order_id=t["order_id"],
                ts_code=t["ts_code"],
                direction=t["direction"],
                volume=t["shares"],
                price=t["price"],
                amount=t["amount"],
                time=t["time"],
            )
            for t in trades
        ],
        total=len(trades),
    )


@router.get("/history/orders", summary="获取历史订单")
async def get_order_history(
    status: Optional[str] = Query(None, description="订单状态过滤"),
    limit: int = Query(100, ge=1, le=500, description="返回数量"),
):
    """
    获取历史订单记录

    - **status**: 状态过滤（pending/submitted/filled/cancelled/rejected）
    - **limit**: 返回数量
    """
    broker = get_paper_broker()
    orders = broker.get_order_history(status, limit)

    return OrderListResponse(
        orders=[
            OrderResponse(
                order_id=o["order_id"],
                ts_code=o["ts_code"],
                direction=o["direction"],
                order_type=o["order_type"],
                price=o["price"] or 0.0,
                volume=o["shares"],
                filled_volume=o["filled_shares"],
                filled_price=o["filled_price"] or 0.0,
                status=o["status"],
                message=o["message"] or "",
                created_at=o["created_at"],
                updated_at=o["updated_at"],
            )
            for o in orders
        ],
        total=len(orders),
    )


# ============= Trading Settings Endpoints =============

@router.get("/brokers", summary="获取支持的券商类型")
async def get_broker_types():
    """
    获取所有支持的券商类型列表
    """
    return {"brokers": BrokerFactory.list_brokers()}


@router.get("/settings", response_model=TradingSettingsResponse, summary="获取交易设置")
async def get_trading_settings():
    """
    获取当前交易设置
    """
    global _current_broker_type

    broker = get_broker()

    # 获取账户信息
    try:
        account = broker.get_account_info()
    except Exception:
        account = None

    return TradingSettingsResponse(
        broker_type=_current_broker_type,
        account_id=broker.account if hasattr(broker, "account") else "default",
        initial_cash=float(getattr(broker, "initial_cash", 1000000)),
        base_url=getattr(broker, "base_url", None),
        api_key=getattr(broker, "api_key", None),
        commission_rate=0.0003,
        stamp_duty_rate=0.001,
        min_commission=5.0,
        max_position_ratio=0.8,
        max_single_trade_ratio=0.2,
        enable_risk_control=True,
        is_connected=broker.is_connected() if broker else False,
    )


@router.post("/settings", response_model=TradingSettingsResponse, summary="更新交易设置")
async def update_trading_settings(request: TradingSettingsRequest):
    """
    更新交易设置

    - 更新券商类型会重新创建 Broker 实例
    - 部分设置需要连接才能生效
    """
    global _broker, _current_broker_type

    # 构建 broker 配置
    config = {
        "account": request.account_id or "default",
        "initial_cash": request.initial_cash or 1000000,
        "base_url": request.base_url,
        "api_key": request.api_key,
        "api_secret": request.api_secret,
    }

    # 创建新的 broker 实例
    try:
        new_broker = BrokerFactory.create(request.broker_type, config)
        _broker = new_broker
        _current_broker_type = request.broker_type
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return TradingSettingsResponse(
        broker_type=request.broker_type,
        account_id=request.account_id or "default",
        initial_cash=request.initial_cash or 1000000,
        base_url=request.base_url,
        api_key=request.api_key,
        commission_rate=request.commission_rate or 0.0003,
        stamp_duty_rate=request.stamp_duty_rate or 0.001,
        min_commission=request.min_commission or 5.0,
        max_position_ratio=request.max_position_ratio or 0.8,
        max_single_trade_ratio=request.max_single_trade_ratio or 0.2,
        enable_risk_control=request.enable_risk_control if request.enable_risk_control is not None else True,
        is_connected=_broker.is_connected() if _broker else False,
    )


@router.post("/connect", summary="连接券商")
async def connect_broker():
    """
    连接到券商

    对于模拟交易，此操作会初始化账户状态
    对于实盘券商，需要先配置正确的连接参数
    """
    broker = get_broker()

    if broker.is_connected():
        return {"success": True, "message": "已经连接"}

    try:
        success = broker.connect()
        if success:
            return {"success": True, "message": "连接成功"}
        else:
            return {"success": False, "message": "连接失败"}
    except Exception as e:
        return {"success": False, "message": f"连接失败: {str(e)}"}


@router.post("/disconnect", summary="断开券商连接")
async def disconnect_broker():
    """
    断开券商连接
    """
    global _broker

    if _broker:
        _broker.disconnect()

    return {"success": True, "message": "已断开连接"}


@router.get("/connection-status", summary="获取连接状态")
async def get_connection_status():
    """
    获取券商连接状态
    """
    global _current_broker_type

    broker = get_broker()

    return {
        "broker_type": _current_broker_type,
        "is_connected": broker.is_connected() if broker else False,
        "account_id": broker.account if broker and hasattr(broker, "account") else None,
    }
