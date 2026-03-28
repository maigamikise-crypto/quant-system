#!/usr/bin/env python3
"""
粤高速A (000429) 价格监控脚本
监控关键价格点位并推送操作建议
"""

import akshare as ak
import time
import datetime
import sys
from typing import Optional, Dict, Any


class StockPriceMonitor:
    """股票价格监控器"""

    def __init__(self, stock_code: str = "000429", stock_name: str = "粤高速A"):
        self.stock_code = stock_code
        self.stock_name = stock_name
        self.last_price = None
        self.price_history = []

        # 关键价格点位配置
        self.price_levels = {
            "resistance_1": {
                "price": 12.55,
                "action": "减仓20%",
                "reason": "触及20日高点阻力位",
                "priority": "high"
            },
            "resistance_2": {
                "price": 12.60,
                "action": "再减仓15%",
                "reason": "突破前高，累计减仓35%",
                "priority": "high"
            },
            "support_1": {
                "price": 12.20,
                "action": "减仓10%",
                "reason": "跌破MA20支撑位",
                "priority": "medium"
            },
            "stop_loss": {
                "price": 11.95,
                "action": "止损减仓15%",
                "reason": "触及止损位",
                "priority": "critical"
            }
        }

        # 已触发提醒记录
        self.triggered_alerts = set()

    def get_realtime_price(self) -> Optional[Dict[str, Any]]:
        """获取实时价格"""
        try:
            # 使用akshare获取A股实时行情
            df = ak.stock_zh_a_spot_em()
            # 筛选目标股票
            stock_row = df[df["代码"] == self.stock_code]

            if not stock_row.empty:
                row = stock_row.iloc[0]
                price_data = {
                    "code": self.stock_code,
                    "name": row["名称"],
                    "price": float(row["最新价"]),
                    "open": float(row["今开"]),
                    "high": float(row["最高"]),
                    "low": float(row["最低"]),
                    "pre_close": float(row["昨收"]),
                    "volume": row["成交量"],
                    "time": datetime.datetime.now().strftime("%H:%M:%S"),
                    "timestamp": datetime.datetime.now()
                }

                # 计算涨跌
                price_data["change"] = float(row["涨跌额"])
                price_data["change_pct"] = float(row["涨跌幅"])

                return price_data

        except Exception as e:
            print(f"❌ 获取价格失败: {e}")

        return None

    def check_price_alerts(self, current_price: float) -> list:
        """检查是否触发价格提醒"""
        alerts = []

        for level_name, level_info in self.price_levels.items():
            level_price = level_info["price"]
            alert_key = f"{level_name}_{current_price:.2f}"

            # 避免重复提醒（允许±0.02元的误差）
            if alert_key in self.triggered_alerts:
                continue

            # 检查是否接近目标价格（±1分钱）
            if abs(current_price - level_price) <= 0.01:
                alerts.append({
                    "level": level_name,
                    "target_price": level_price,
                    "current_price": current_price,
                    **level_info
                })
                self.triggered_alerts.add(alert_key)

            # 检查是否突破阻力位
            if level_name.startswith("resistance") and current_price >= level_price * 0.995:
                if alert_key not in self.triggered_alerts:
                    alerts.append({
                        "level": level_name,
                        "target_price": level_price,
                        "current_price": current_price,
                        **level_info
                    })
                    self.triggered_alerts.add(alert_key)

            # 检查是否跌破支撑位
            if level_name.startswith("support") and current_price <= level_price * 1.005:
                if alert_key not in self.triggered_alerts:
                    alerts.append({
                        "level": level_name,
                        "target_price": level_price,
                        "current_price": current_price,
                        **level_info
                    })
                    self.triggered_alerts.add(alert_key)

        return alerts

    def print_alert(self, alert: dict):
        """打印提醒信息"""
        priority_emoji = {
            "critical": "🚨",
            "high": "⚠️",
            "medium": "📢"
        }

        emoji = priority_emoji.get(alert["priority"], "📊")

        print("\n" + "=" * 60)
        print(f"{emoji} 价格提醒 - {self.stock_name} ({self.stock_code})")
        print("=" * 60)
        print(f"⏰ 时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"💰 当前价格: {alert['current_price']:.2f} 元")
        print(f"🎯 目标价格: {alert['target_price']:.2f} 元")
        print(f"📋 原因: {alert['reason']}")
        print(f"🔔 建议操作: {alert['action']}")
        print("=" * 60)

        # 播放系统提示音（如果可用）
        try:
            import os
            os.system('afplay /System/Library/Sounds/Ping.aiff 2>/dev/null || echo ""')
        except:
            pass

    def print_status(self, price_data: dict):
        """打印当前状态"""
        change_emoji = "📈" if price_data["change"] >= 0 else "📉"
        change_sign = "+" if price_data["change"] >= 0 else ""

        print(f"\r[{price_data['time']}] "
              f"{self.stock_name}: {price_data['price']:.2f} "
              f"{change_emoji}{change_sign}{price_data['change']:.2f} "
              f"({change_sign}{price_data['change_pct']:.2f}%) "
              f"| 高:{price_data['high']:.2f} 低:{price_data['low']:.2f}",
              end="", flush=True)

    def run(self, interval: int = 5):
        """
        启动监控
        :param interval: 刷新间隔（秒）
        """
        print("\n" + "=" * 60)
        print(f"📊 启动 {self.stock_name} ({self.stock_code}) 价格监控")
        print("=" * 60)
        print(f"💰 成本价: 12.47元")
        print(f"📊 持仓: 60% (建议降至15-20%)")
        print(f"\n🎯 关键价格点位:")
        print(f"   📈 阻力位:")
        print(f"      - 12.55元: 减仓20% (20日高点)")
        print(f"      - 12.60元+: 再减仓15% (突破前高)")
        print(f"   📉 支撑位:")
        print(f"      - 12.20元: 减仓10% (跌破MA20)")
        print(f"      - 11.95元: 止损减仓15% (止损位)")
        print(f"\n⏱️  刷新频率: 每{interval}秒")
        print(f"📢 提醒后按回车键可清除该提醒")
        print("=" * 60)
        print("\n按 Ctrl+C 停止监控\n")

        try:
            while True:
                # 只在交易时间监控
                now = datetime.datetime.now()
                weekday = now.weekday()
                hour = now.hour
                minute = now.minute

                # 检查是否为交易日 (周一到周五)
                is_trading_day = weekday < 5

                # 检查是否为交易时间
                morning_session = 9 <= hour < 11 or (hour == 11 and minute <= 30)
                afternoon_session = 13 <= hour < 15
                is_trading_time = morning_session or afternoon_session

                if is_trading_day and is_trading_time:
                    # 获取实时价格
                    price_data = self.get_realtime_price()

                    if price_data:
                        # 更新价格历史
                        self.price_history.append(price_data)
                        if len(self.price_history) > 100:
                            self.price_history.pop(0)

                        # 打印当前状态
                        self.print_status(price_data)

                        # 检查价格提醒
                        alerts = self.check_price_alerts(price_data["price"])
                        for alert in alerts:
                            self.print_alert(alert)

                        self.last_price = price_data["price"]

                else:
                    # 非交易时间
                    status = "周末" if weekday >= 5 else "非交易时间"
                    print(f"\r[{now.strftime('%H:%M:%S')}] ⏸️ {status}，监控暂停中...",
                          end="", flush=True)

                    # 非交易时间增加检查间隔
                    time.sleep(60)
                    continue

                # 等待下一次刷新
                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\n" + "=" * 60)
            print("✅ 价格监控已停止")
            print("=" * 60)

            # 打印监控总结
            if self.price_history:
                prices = [p["price"] for p in self.price_history]
                high = max(prices)
                low = min(prices)
                avg = sum(prices) / len(prices)

                print(f"\n📊 监控期间统计:")
                print(f"   最高价: {high:.2f} 元")
                print(f"   最低价: {low:.2f} 元")
                print(f"   均价:   {avg:.2f} 元")
                print(f"   数据点: {len(prices)} 个")


def quick_check(stock_code: str = "000429"):
    """快速查询当前价格"""
    try:
        df = ak.stock_zh_a_spot_em()
        stock_row = df[df["代码"] == stock_code]

        if not stock_row.empty:
            row = stock_row.iloc[0]
            name = row["名称"]
            price = float(row["最新价"])
            change_pct = float(row["涨跌幅"])
            change = float(row["涨跌额"])
            high = float(row["最高"])
            low = float(row["最低"])
            volume = row["成交量"]

            change_emoji = "📈" if change_pct >= 0 else "📉"
            print(f"\n📊 {name} ({stock_code})")
            print(f"💰 当前价格: {price:.2f} 元")
            print(f"{change_emoji} 涨跌额: {change:+.2f} 元 ({change_pct:+.2f}%)")
            print(f"📊 最高: {high:.2f} 元 | 最低: {low:.2f} 元")
            print(f"📈 成交量: {volume:,.0f} 手")

            # 显示操作建议
            if price >= 12.55:
                print(f"\n⚠️ 操作建议: 当前价格接近/突破阻力位，建议减仓20%")
            elif price >= 12.47:
                print(f"\n📊 当前价位持平，可考虑减仓")
            elif price <= 12.20:
                print(f"\n⚠️ 已跌破MA20支撑位，建议减仓10%")
            elif price <= 11.95:
                print(f"\n🚨 已触及止损位，建议止损减仓")
            else:
                print(f"\n📊 价格处于正常区间，可继续持有观望")

    except Exception as e:
        print(f"❌ 查询失败: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="股票价格监控工具")
    parser.add_argument("--check", "-c", action="store_true",
                        help="快速查询当前价格")
    parser.add_argument("--interval", "-i", type=int, default=5,
                        help="监控刷新间隔（秒），默认5秒")

    args = parser.parse_args()

    if args.check:
        quick_check()
    else:
        monitor = StockPriceMonitor()
        monitor.run(interval=args.interval)
