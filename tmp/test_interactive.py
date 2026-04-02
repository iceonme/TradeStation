import asyncio
import os
import sys
import socketio
import time
import json
from threading import Thread
from datetime import datetime

# 确保能导入 console 模块
sys.path.append(os.getcwd())

from console.runner.dashboard_skill import DashboardSkill
from console.runner.ats_engine import ATSEngine

def run_interactive_test():
    print("--- Dashboard 交互与日志审计测试 (用例 08, 09) ---")
    
    engine = ATSEngine()
    dash = DashboardSkill(port=5222)
    dash.register_strategy("v93_interact", "cartridges/strategies/v93_innovation")
    engine.add_skill(dash)
    
    # 记录总线上的 control_request
    control_received = []
    engine.bus.subscribe("control_request", lambda data: control_received.append(data))
    
    def start_engine():
        asyncio.run(engine.run())
    
    Thread(target=start_engine, daemon=True).start()
    time.sleep(2)
    
    # 用例 08: 策略重置指令控制链路
    sio = socketio.Client()
    sio.connect("http://127.0.0.1:5222")
    sio.emit('join', {'strategy_id': 'v93_interact'})
    
    print("[Test] UI 发送重置指令 (reset_strategy)...")
    sio.emit('reset_strategy', {'strategy_id': 'v93_interact'})
    time.sleep(1)
    
    # 额外发送一个行情事件以确保黑匣子有记录
    from console.core import MarketData
    from console.protocol import MarketUpdateEvent
    md = MarketData(timestamp=datetime.now(), symbol="ETH-USDT-SWAP", 
                    open=2500, high=2510, low=2490, close=2505, volume=100)
    asyncio.run(engine.bus.emit("market_update", MarketUpdateEvent(data=md)))
    time.sleep(1)

    has_control = len(control_received) > 0 and control_received[0].get('cmd') == 'reset'
    print(f"[通过] 用例 08 (控制链): {has_control}")
    
    # 用例 09: 数据黑匣子完整性验证
    print("[Test] 检查黑匣子日志文件...")
    log_file = engine.log_file
    sio.disconnect()
    time.sleep(1)
    
    has_log = os.path.exists(log_file)
    log_content = []
    if has_log:
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    log_content.append(json.loads(line))
                except:
                    pass
                
    # 检查日志中是否有 MarketUpdateEvent 或 dict (control_request)
    has_event_record = any(d.get('event') == 'MarketUpdateEvent' or d.get('event') == 'dict' for d in log_content)
    print(f"[通过] 用例 09 (日志核对): {has_log and has_event_record}")
    
    if not has_control:
        sys.exit(1)

if __name__ == "__main__":
    run_interactive_test()
