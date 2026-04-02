import asyncio
import os
import sys
from datetime import datetime

# 确保能导入 console 模块
sys.path.append(os.getcwd())

from console.runner.ats_engine import ATSEngine, StrategySlot
from console.runner.dashboard_skill import DashboardSkill
from console.protocol import MarketUpdateEvent, AccountUpdateEvent
from console.core import MarketData, Position

async def test_dashboard_integration():
    print("--- Dashboard 集成测试启动 ---")
    
    # 1. 初始化引擎
    engine = ATSEngine()
    
    # 2. 初始化 DashboardSkill
    dash = DashboardSkill(port=5066)
    # 模拟注册 V93 策略 (假设路径存在)
    v93_path = "cartridges/strategies/v93_innovation"
    dash.register_strategy("v93_innovation", v93_path, display_name="V9.3 Innovation")
    
    engine.add_skill(dash)
    
    # 3. 模拟发送事件
    async def simulate_events():
        await asyncio.sleep(2) # 等待服务器启动
        print("[Test] 正在模拟行情更新事件...")
        
        md = MarketData(
            timestamp=datetime.now(),
            symbol="ETH-USDT-SWAP",
            open=2500.0, high=2510.0, low=2490.0, close=2505.0, volume=100.0
        )
        await engine.bus.emit("market_update", MarketUpdateEvent(data=md))
        
        print("[Test] 正在模拟账户更新事件...")
        await engine.bus.emit("account_update", AccountUpdateEvent(
            cash=10000.0,
            positions={"ETH-USDT-SWAP": Position(symbol="ETH-USDT-SWAP", size=0.1, avg_price=2500.0, entry_time=datetime.now())},
            total_value=10000.5
        ))
        
        print("[Test] 事件模拟完成，检查控制台输出。")
        await asyncio.sleep(2)
        # engine.stop() # 保持一段时间观察

    # 4. 运行引擎
    try:
        # 并发运行模拟脚本
        asyncio.create_task(simulate_events())
        await engine.run()
    except KeyboardInterrupt:
        await engine.stop()

if __name__ == "__main__":
    asyncio.run(test_dashboard_integration())
