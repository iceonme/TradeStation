# ADR004: CTS Dashboard 数据交换标准 (DDES)

## 状态
已通过 (Accepted) - 2026-03-25

## 标准定义 (Protocol Definition)

为了实现 UI 与策略逻辑的完全解耦，定义以下 4 类核心通信协议。

### 1. 历史全景协议 (History Wave: `ui_history_update`)
- **触发场景**：策略初始化完成（预热结束）或接收到 `ui_snapshot_request`。
- **Payload 结构**：
  ```json
  {
    "strategy_id": "v93_innovation",
    "data": [
      {"timestamp": 1774442580, "open": 2175.58, "high": 2176.18, "low": 2173.02, "close": 2173.52, "volume": 6189841.68},
      ...
    ]
  }
  ```
- **关键约束**：
    - 数据量 $N \ge 360$ 根。
    - 所有时间戳必须满足 ADR003 (Unix Epoch Seconds)。

### 2. 实时状态协议 (Live Sync: `ui_update`)
- **触发场景**：每一根 Tick 行情变动或账户状态变化（频率 $\sim$ 0.5-2s）。
- **Payload 结构**：
  ```json
  {
    "strategy_id": "v93_innovation",
    "data": {
      "strategy": {
        "rsi": 46.9, 
        "grid_prices": [2193.1, 2188.5, ...],
        "daily_reset": 0
      },
      "market_data": {"timestamp": 1774444680, "close": 2180.72, ...},
      "cash": 5000.0,
      "total_value": 5000.0,
      "positions": {}
    }
  }
  ```

### 3. 握手请求协议 (Handshake: `ui_snapshot_request`)
- **发起方**：Dashboard UI 客户端（浏览器加载时）。
- **机制**：客户端发出请求 -> DashboardSkill 转发请求 -> 策略响应（先发 History，后发 Status）。

### 4. 信号对齐规范 (Coordinate Alignment)
- **要求**：UI 绘制的多条曲线（K 线、指标、资产）必须使用同一时间轴。
- **对齐**：当产生 K 线更新时，UI 必须同步在 RSI 或 PNL 的对应 X 坐标点执行 `setData` 或 `update`。

## 架构优势
1. **策略即服务**：任何新策略只要继承 `BaseStrategy` 并发射上述包，即可在 1 分钟内点亮 Dashboard。
2. **零耦合渲染**：前端无需知道策略逻辑，只需按 DDES 字典解包即可。

---
**核准人**：Antigravity / USER
