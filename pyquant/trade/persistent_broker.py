# -*- coding: utf-8 -*-
"""
持久化模拟券商 - Persistent Paper Trading Broker

支持数据库持久化的模拟交易
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict
from sqlalchemy import select
from sqlalchemy.orm import Session

from .paper_broker import PaperBroker
from .broker import Order, OrderType, OrderStatus
from pyquant.data.database import get_session
from pyquant.data.models import (
    TradingAccount,
    TradingPosition,
    TradingOrder,
    TradingTrade,
)


class PersistentPaperBroker(PaperBroker):
    """
    持久化模拟券商

    继承 PaperBroker，添加数据库持久化功能:
    - 账户资金持久化
    - 持仓记录持久化
    - 订单记录持久化
    - 成交记录持久化
    """

    DEFAULT_ACCOUNT_ID = "default_paper_account"

    def __init__(
        self,
        account_id: str = DEFAULT_ACCOUNT_ID,
        initial_cash: Decimal = Decimal("1000000"),
        data_source: Optional[str] = None,
    ):
        super().__init__(account_id, initial_cash, data_source)
        self.account_id = account_id
        self._load_from_database()

    def _get_session(self) -> Session:
        """获取数据库会话"""
        return get_session()

    def _load_from_database(self) -> None:
        """从数据库加载账户状态"""
        session = self._get_session()
        try:
            # 加载账户
            account = session.execute(
                select(TradingAccount).where(
                    TradingAccount.account_id == self.account_id
                )
            ).scalar_one_or_none()

            if account:
                # 恢复账户状态
                self.initial_cash = account.initial_cash
                self.cash = account.cash
                self.frozen_cash = account.frozen_cash
                self._connected = True

                # 恢复持仓
                positions = session.execute(
                    select(TradingPosition).where(
                        TradingPosition.account_id == self.account_id
                    )
                ).scalars().all()

                for pos in positions:
                    self.positions[pos.ts_code] = {
                        "ts_code": pos.ts_code,
                        "shares": pos.shares,
                        "available_shares": pos.available_shares,
                        "cost_price": Decimal(str(pos.cost_price)),
                        "current_price": Decimal(str(pos.cost_price)),
                        "today_bought": False,
                    }

                # 恢复订单
                orders = session.execute(
                    select(TradingOrder).where(
                        TradingOrder.account_id == self.account_id
                    ).order_by(TradingOrder.created_at)
                ).scalars().all()

                for order in orders:
                    self.orders[order.order_id] = Order(
                        ts_code=order.ts_code,
                        direction=order.direction,
                        shares=order.shares,
                        order_type=OrderType.MARKET if order.order_type == "market" else OrderType.LIMIT,
                        price=order.price,
                        order_id=order.order_id,
                        status=OrderStatus(order.status),
                        filled_shares=order.filled_shares,
                        filled_price=order.filled_price,
                        create_time=order.created_at,
                        update_time=order.updated_at,
                        message=order.message or "",
                    )
                    if order.order_id.startswith("PAPER"):
                        try:
                            num = int(order.order_id[5:])
                            if num > self._order_counter:
                                self._order_counter = num
                        except ValueError:
                            pass

                # 恢复今日成交
                today = datetime.now().date()
                trades = session.execute(
                    select(TradingTrade).where(
                        TradingTrade.account_id == self.account_id,
                        TradingTrade.trade_time >= datetime.combine(today, datetime.min.time())
                    ).order_by(TradingTrade.trade_time)
                ).scalars().all()

                self.today_trades = [
                    {
                        "order_id": t.order_id,
                        "ts_code": t.ts_code,
                        "direction": t.direction,
                        "shares": t.shares,
                        "price": float(t.price),
                        "time": str(t.trade_time),
                        "amount": float(t.amount),
                    }
                    for t in trades
                ]

            else:
                # 创建新账户
                self._create_account(session)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _create_account(self, session: Session) -> None:
        """创建新账户"""
        account = TradingAccount(
            account_id=self.account_id,
            initial_cash=self.initial_cash,
            cash=self.cash,
            frozen_cash=self.frozen_cash,
        )
        session.add(account)

    def _save_account(self) -> None:
        """保存账户状态"""
        session = self._get_session()
        try:
            account = session.execute(
                select(TradingAccount).where(
                    TradingAccount.account_id == self.account_id
                )
            ).scalar_one_or_none()

            if account:
                account.cash = self.cash
                account.frozen_cash = self.frozen_cash
            else:
                self._create_account(session)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _save_position(self, ts_code: str) -> None:
        """保存持仓"""
        session = self._get_session()
        try:
            position = session.execute(
                select(TradingPosition).where(
                    TradingPosition.account_id == self.account_id,
                    TradingPosition.ts_code == ts_code,
                )
            ).scalar_one_or_none()

            pos_data = self.positions.get(ts_code)

            if pos_data:
                if position:
                    position.shares = pos_data["shares"]
                    position.available_shares = pos_data.get("available_shares", pos_data["shares"])
                    position.cost_price = pos_data["cost_price"]
                else:
                    position = TradingPosition(
                        account_id=self.account_id,
                        ts_code=ts_code,
                        shares=pos_data["shares"],
                        available_shares=pos_data.get("available_shares", pos_data["shares"]),
                        cost_price=pos_data["cost_price"],
                    )
                    session.add(position)
            elif position:
                # 持仓已清空，删除记录
                session.delete(position)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _delete_position(self, ts_code: str) -> None:
        """删除持仓记录"""
        session = self._get_session()
        try:
            position = session.execute(
                select(TradingPosition).where(
                    TradingPosition.account_id == self.account_id,
                    TradingPosition.ts_code == ts_code,
                )
            ).scalar_one_or_none()

            if position:
                session.delete(position)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _save_order(self, order: Order) -> None:
        """保存订单"""
        session = self._get_session()
        try:
            trading_order = session.execute(
                select(TradingOrder).where(
                    TradingOrder.order_id == order.order_id
                )
            ).scalar_one_or_none()

            if trading_order:
                trading_order.filled_shares = order.filled_shares
                trading_order.filled_price = order.filled_price
                trading_order.status = order.status.value
                trading_order.message = order.message
            else:
                trading_order = TradingOrder(
                    account_id=self.account_id,
                    order_id=order.order_id,
                    ts_code=order.ts_code,
                    direction=order.direction,
                    order_type=order.order_type.value,
                    price=order.price,
                    shares=order.shares,
                    filled_shares=order.filled_shares,
                    filled_price=order.filled_price,
                    status=order.status.value,
                    message=order.message,
                )
                session.add(trading_order)

            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def _save_trade(self, trade: Dict) -> None:
        """保存成交记录"""
        session = self._get_session()
        try:
            trading_trade = TradingTrade(
                account_id=self.account_id,
                order_id=trade["order_id"],
                ts_code=trade["ts_code"],
                direction=trade["direction"],
                shares=trade["shares"],
                price=Decimal(str(trade["price"])),
                amount=Decimal(str(trade["amount"])),
                trade_time=datetime.now(),
            )
            session.add(trading_trade)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    # Override methods from PaperBroker

    def _execute_order(self, order: Order, exec_price: Optional[Decimal] = None) -> Order:
        """执行订单（重写以添加持久化）"""
        result = super()._execute_order(order, exec_price)

        if result.status == OrderStatus.FILLED:
            # 保存账户状态
            self._save_account()

            # 保存持仓
            if order.direction == "buy":
                self._save_position(order.ts_code)
            else:
                if order.ts_code not in self.positions:
                    self._delete_position(order.ts_code)
                else:
                    self._save_position(order.ts_code)

            # 保存订单
            self._save_order(result)

            # 保存成交记录
            if self.today_trades:
                self._save_trade(self.today_trades[-1])

        return result

    def cancel_order(self, order_id: str) -> bool:
        """撤单（重写以添加持久化）"""
        result = super().cancel_order(order_id)
        if result:
            # 保存账户状态
            self._save_account()
            # 保存订单状态
            order = self.orders.get(order_id)
            if order:
                self._save_order(order)
        return result

    def reset_today(self) -> None:
        """重置今日状态（重写以添加持久化）"""
        super().reset_today()
        self._save_account()

    def reset_account(self, initial_cash: Optional[Decimal] = None) -> None:
        """
        重置账户

        Args:
            initial_cash: 初始资金（可选，默认使用当前设置）
        """
        if initial_cash:
            self.initial_cash = initial_cash

        session = self._get_session()
        try:
            # 删除所有相关数据
            session.query(TradingTrade).where(
                TradingTrade.account_id == self.account_id
            ).delete()

            session.query(TradingOrder).where(
                TradingOrder.account_id == self.account_id
            ).delete()

            session.query(TradingPosition).where(
                TradingPosition.account_id == self.account_id
            ).delete()

            # 重置账户
            account = session.execute(
                select(TradingAccount).where(
                    TradingAccount.account_id == self.account_id
                )
            ).scalar_one_or_none()

            if account:
                account.initial_cash = self.initial_cash
                account.cash = self.initial_cash
                account.frozen_cash = Decimal("0")

            session.commit()

            # 重置内存状态
            self.cash = self.initial_cash
            self.frozen_cash = Decimal("0")
            self.positions.clear()
            self.orders.clear()
            self.today_trades.clear()
            self._order_counter = 0

        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_trade_history(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """
        获取历史成交记录

        Args:
            start_date: 开始日期
            end_date: 结束日期
            limit: 返回数量限制

        Returns:
            成交记录列表
        """
        session = self._get_session()
        try:
            query = session.query(TradingTrade).where(
                TradingTrade.account_id == self.account_id
            )

            if start_date:
                query = query.where(TradingTrade.trade_time >= start_date)
            if end_date:
                query = query.where(TradingTrade.trade_time <= end_date)

            query = query.order_by(TradingTrade.trade_time.desc()).limit(limit)

            trades = query.all()

            return [
                {
                    "order_id": t.order_id,
                    "ts_code": t.ts_code,
                    "direction": t.direction,
                    "shares": t.shares,
                    "price": float(t.price),
                    "amount": float(t.amount),
                    "time": str(t.trade_time),
                }
                for t in trades
            ]
        finally:
            session.close()

    def get_order_history(
        self,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """
        获取历史订单记录

        Args:
            status: 订单状态过滤
            limit: 返回数量限制

        Returns:
            订单记录列表
        """
        session = self._get_session()
        try:
            query = session.query(TradingOrder).where(
                TradingOrder.account_id == self.account_id
            )

            if status:
                query = query.where(TradingOrder.status == status)

            query = query.order_by(TradingOrder.created_at.desc()).limit(limit)

            orders = query.all()

            return [
                {
                    "order_id": o.order_id,
                    "ts_code": o.ts_code,
                    "direction": o.direction,
                    "order_type": o.order_type,
                    "price": float(o.price) if o.price else None,
                    "shares": o.shares,
                    "filled_shares": o.filled_shares,
                    "filled_price": float(o.filled_price) if o.filled_price else None,
                    "status": o.status,
                    "message": o.message,
                    "created_at": str(o.created_at),
                    "updated_at": str(o.updated_at),
                }
                for o in orders
            ]
        finally:
            session.close()