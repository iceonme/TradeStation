import asyncio
import os
import sys
import socketio
import time
from threading import Thread
from datetime import datetime

# 确保能导入 console 模块
sys.path.append(os.getcwd())

from console.runner.dashboard_skill import DashboardSkill
from console.runner.ats_engine import ATSEngine
from console.protocol import MarketUpdateEvent, AccountUpdateEvent, ExecutionReportEvent
from console.core import MarketData, Position, Order, FillEvent, Side, OrderType, OrderStatus

def run_functional_test():
    print("--- Dashboard 功能测试 (用例 03, 04, 05) ---")
    
    # 1. 设置引擎与 Dashboard
    engine = ATSEngine()
    dash = DashboardSkill(port=5099)
    v93_path = "cartridges/strategies/v93_innovation"
    dash.register_strategy("v93_innovation", v93_path, display_name="V9.3 Innovation")
    engine.add_skill(dash)
    
    # 在后台启动引擎
    def start_engine():
        asyncio.run(engine.run())
    
    engine_thread = Thread(target=start_engine, daemon=True)
    engine_thread.start()
    
    time.sleep(3) # 等待就绪
    
    # 2. Socket.IO 客户端
    sio = socketio.Client()
    received_data = []

    @sio.on('update')
    def on_update(data):
        # print(f"[Client] 收到更新: {data}")
        received_data.append(data)

    try:
        sio.connect("http://127.0.0.1:5099")
        sio.emit('join', {'strategy_id': 'v93_innovation'})
        time.sleep(1)
        
        # 用例 03: 实时行情同步
        print("[Test] 模拟行情事件...")
        md = MarketData(
            timestamp=datetime.now(), symbol="ETH-USDT-SWAP",
            open=2500, high=2510, low=2490, close=2505, volume=100
        )
        asyncio.run(engine.bus.emit("market_update", MarketUpdateEvent(data=md)))
        time.sleep(1)
        
        # 用例 04: 账户/持仓快照推流
        print("[Test] 模拟账户事件...")
        asyncio.run(engine.bus.emit("account_update", AccountUpdateEvent(
            cash=8888.0, positions={}, total_value=8888.0
        )))
        time.sleep(1)
        
        # 用例 05: 交易历史记录
        print("[Test] 模拟成交事件...")
        order = Order(order_id="test_ord_1", symbol="ETH-USDT-SWAP", side=Side.BUY, 
                      size=1.0, order_type=OrderType.MARKET, status=OrderStatus.FILLED)
        fill = FillEvent(order_id="test_ord_1", symbol="ETH-USDT-SWAP", side=Side.BUY,
                         filled_size=1.0, filled_price=2500.0, timestamp=datetime.now())
        asyncio.run(engine.bus.emit("execution_report", ExecutionReportEvent(
            order=order, fill=fill, status=OrderStatus.FILLED, strategy_id="v93_innovation"
        )))
        time.sleep(1)
        
        # 结果校验
        print("\n收到数据包总数:", len(received_data))
        has_price = any('prices' in d for d in received_data)
        has_cash = any('cash' in d and d['cash'] == 8888.0 for d in received_data)
        has_trades = any('trades' in d for d in received_data)
        
        print(f"[通过] 用例 03 (行情): {has_price}")
        print(f"[通过] 用例 04 (账户): {has_cash}")
        print(f"[通过] 用例 05 (成交): {has_trades}")
        
    finally:
        sio.disconnect()
        # 引擎会随进程结束而关闭

if __name__ == "__main__":
    run_functional_test()
