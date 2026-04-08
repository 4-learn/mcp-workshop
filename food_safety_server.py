from mcp.server.fastmcp import FastMCP

mcp = FastMCP("食品產線監控系統")

PRODUCTION_LINES = {
    "line-A": {
        "name": "冷凍水餃產線",
        "status": "正常運轉",
        "temperature": -18.2,
        "humidity": 45.0,
        "temp_log": [-18.1, -18.3, -18.2, -17.9, -18.4],
        "alerts": [],
    },
    "line-B": {
        "name": "鮮食便當產線",
        "status": "溫度異常",
        "temperature": 28.5,
        "humidity": 72.0,
        "temp_log": [24.0, 25.1, 26.8, 28.5],
        "alerts": ["溫度超過 25°C 上限", "濕度超過 70% 上限"],
    },
    "line-C": {
        "name": "麵包烘焙產線",
        "status": "停機維護",
        "temperature": 22.0,
        "humidity": 50.0,
        "temp_log": [180.0, 179.5, 0.0, 22.0],
        "alerts": ["烤箱異常斷電"],
    },
}


@mcp.tool()
def get_line_status(line_id: str) -> str:
    """查詢指定產線的即時狀態，包含溫度、濕度和警報。

    Args:
        line_id: 產線編號，例如 'line-A', 'line-B', 'line-C'
    """
    line = PRODUCTION_LINES.get(line_id)
    if not line:
        return f"找不到產線 {line_id}，可用產線：{', '.join(PRODUCTION_LINES.keys())}"

    alerts_text = "、".join(line["alerts"]) if line["alerts"] else "無"
    return (
        f"產線：{line['name']}\n"
        f"狀態：{line['status']}\n"
        f"目前溫度：{line['temperature']}°C\n"
        f"目前濕度：{line['humidity']}%\n"
        f"警報：{alerts_text}"
    )


@mcp.tool()
def list_alerts() -> str:
    """列出目前所有產線的異常警報。"""
    results = []
    for lid, line in PRODUCTION_LINES.items():
        if line["alerts"]:
            alerts = "\n".join(f"  ⚠ {a}" for a in line["alerts"])
            results.append(f"[{lid}] {line['name']}：\n{alerts}")

    if not results:
        return "目前沒有任何異常警報"
    return "\n".join(results)


@mcp.tool()
def get_temperature_log(line_id: str) -> str:
    """查詢指定產線的最近溫度紀錄與趨勢。

    Args:
        line_id: 產線編號，例如 'line-A', 'line-B', 'line-C'
    """
    line = PRODUCTION_LINES.get(line_id)
    if not line:
        return f"找不到產線 {line_id}"

    log = line["temp_log"]
    log_str = " → ".join(f"{t}°C" for t in log)

    if len(log) >= 2:
        diff = log[-1] - log[0]
        if abs(diff) < 2:
            trend = "穩定"
        elif diff > 0:
            trend = "上升中"
        else:
            trend = "異常下降（可能設備斷電）" if diff < -50 else "下降中"
    else:
        trend = "資料不足"

    return f"最近 {len(log)} 筆溫度紀錄：{log_str}\n趨勢：{trend}"


if __name__ == "__main__":
    mcp.run()
