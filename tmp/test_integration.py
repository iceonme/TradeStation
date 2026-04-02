import asyncio
import os
import sys
import requests
import time
from threading import Thread

# 确保能导入 console 模块
sys.path.append(os.getcwd())

from console.runner.dashboard_skill import DashboardSkill

def run_test():
    print("--- Dashboard 集成测试 (用例 01 & 02) ---")
    
    # 1. 初始化并注册
    dash = DashboardSkill(port=5088) # 使用不同端口避免冲突
    v93_path = "cartridges/strategies/v93_innovation"
    dash.register_strategy("v93_innovation", v93_path, display_name="V9.3 Innovation")
    
    # 2. 启动服务器 (后台线程)
    def start_dash():
        asyncio.run(dash.start())
    
    t = Thread(target=start_dash, daemon=True)
    t.start()
    
    time.sleep(3) # 等待服务器就绪
    
    base_url = "http://127.0.0.1:5088"
    results = []
    
    # 用例 01: 自动发现与注册
    try:
        resp = requests.get(f"{base_url}/strategy/v93_innovation/")
        if resp.status_code == 200 and "V9.3 Innovation" in resp.text:
            results.append(("用例 01 (注册)", "通过"))
        else:
            results.append(("用例 01 (注册)", f"失败: {resp.status_code}"))
    except Exception as e:
        results.append(("用例 01 (注册)", f"异常: {e}"))
        
    # 用例 02: 静态资源映射
    resources = ["style.css", "script.js"]
    for res in resources:
        try:
            resp = requests.get(f"{base_url}/strategy/v93_innovation/{res}")
            if resp.status_code == 200:
                results.append((f"用例 02 ({res})", "通过"))
            else:
                results.append((f"用例 02 ({res})", f"失败: {resp.status_code}"))
        except Exception as e:
            results.append((f"用例 02 ({res})", f"异常: {e}"))
            
    # 输出结果
    print("\n测试结果汇总:")
    for name, status in results:
        print(f"[{status}] {name}")
    
    # 结束后会自动关闭线程

if __name__ == "__main__":
    run_test()
