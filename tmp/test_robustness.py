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
from console.protocol import MarketUpdateEvent
from console.core import MarketData

def run_performance_test():
    print("--- Dashboard 压力与稳健性测试 (用例 06, 07) ---")
    
    engine = ATSEngine()
    dash = DashboardSkill(port=5111)
    dash.register_strategy("v93_stress", "cartridges/strategies/v93_innovation")
    engine.add_skill(dash)
    
    def start_engine():
        asyncio.run(engine.run())
    
    Thread(target=start_engine, daemon=True).start()
    time.sleep(2)
    
    # 用例 06: 高频并行压力
    print("[Test] 开始高频压力测试 (50ms 间隔, 50 次)...")
    sio = socketio.Client()
    received_count = 0
    @sio.on('update')
    def on_update(data):
        nonlocal received_count
        received_count += 1
        
    sio.connect("http://127.0.0.1:5111")
    sio.emit('join', {'strategy_id': 'v93_stress'})
    
    start_time = time.time()
    for i in range(50):
        md = MarketData(
            timestamp=datetime.now(), symbol="ETH-USDT-SWAP",
            open=2500+i, high=2510+i, low=2490+i, close=2505+i, volume=100
        )
        asyncio.run(engine.bus.emit("market_update", MarketUpdateEvent(data=md)))
        time.sleep(0.05)
    
    end_time = time.time()
    print(f"[Test] 压力测试执行完毕，耗时: {end_time - start_time:.2f}s")
    print(f"收到更新包数量: {received_count}")
    
    # 用例 07: 异常恢复 (Reload)
    print("[Test] 模拟浏览器刷新 (断开后重连并 Join)...")
    sio.disconnect()
    time.sleep(0.5)
    
    # 记录重连后的第一包数据
    snapshot_received = False
    new_sio = socketio.Client()
    @new_sio.on('update')
    def on_reload_update(data):
        nonlocal snapshot_received
        if 'prices' in data and 'ETH-USDT-SWAP' in data['prices']:
            snapshot_received = True
            
    new_sio.connect("http://127.0.0.1:5111")
    new_sio.emit('join', {'strategy_id': 'v93_stress'})
    time.sleep(1)
    
    print(f"[通过] 用例 06 (高频): {received_count >= 50}")
    print(f"[通过] 用例 07 (恢复): {snapshot_received}")
    
    new_sio.disconnect()

if __name__ == "__main__":
    run_performance_test()
