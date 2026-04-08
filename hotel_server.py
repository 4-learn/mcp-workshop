from fastapi import FastAPI
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("飯店設備管理系統")

ROOMS = {
    "101": {
        "type": "標準雙人房", "floor": 1,
        "devices": {
            "air_conditioner": {"status": "正常", "temperature": 24.0},
            "water_heater": {"status": "異常", "error": "溫度感測器故障"},
            "door_lock": {"status": "正常", "battery": 85},
        },
    },
    "502": {
        "type": "豪華套房", "floor": 5,
        "devices": {
            "air_conditioner": {"status": "正常", "temperature": 22.0},
            "water_heater": {"status": "正常"},
            "door_lock": {"status": "低電量", "battery": 12},
        },
    },
}

MAINTENANCE_REQUESTS = [
    {"id": "MR-001", "room": "101", "device": "water_heater", "description": "溫度感測器故障，無法調節水溫", "priority": "高", "status": "待處理"},
    {"id": "MR-002", "room": "502", "device": "door_lock", "description": "電池電量過低，需更換", "priority": "中", "status": "待處理"},
]


# === MCP Tools ===

@mcp.tool()
def get_room_status(room_id: str) -> str:
    """查詢指定房間的設備狀態（空調、熱水器、門鎖）。

    Args:
        room_id: 房間號碼，例如 '101', '502'
    """
    room = ROOMS.get(room_id)
    if not room:
        return f"找不到房間 {room_id}"

    lines = [f"房間：{room_id}（{room['type']}，{room['floor']} 樓）"]
    device_names = {"air_conditioner": "空調", "water_heater": "熱水器", "door_lock": "門鎖"}

    for dev_key, dev_info in room["devices"].items():
        name = device_names.get(dev_key, dev_key)
        status = dev_info["status"]
        extra = ""
        if "temperature" in dev_info:
            extra = f"（{dev_info['temperature']}°C）"
        elif "battery" in dev_info:
            extra = f"（電量 {dev_info['battery']}%）"
        if "error" in dev_info:
            lines.append(f"  {name}：⚠ {status} — {dev_info['error']}")
        else:
            lines.append(f"  {name}：{status}{extra}")

    return "\n".join(lines)


@mcp.tool()
def list_maintenance_requests() -> str:
    """列出目前所有待處理的維修請求。"""
    pending = [r for r in MAINTENANCE_REQUESTS if r["status"] == "待處理"]
    if not pending:
        return "目前沒有待處理的維修請求"

    lines = []
    for r in pending:
        lines.append(f"[{r['id']}] {r['room']} 號房 - {r['device']}\n  {r['description']}（優先：{r['priority']}）")
    return "\n".join(lines)


@mcp.tool()
def report_issue(room: str, device: str, description: str) -> str:
    """回報新的設備問題。

    Args:
        room: 房間號碼
        device: 設備名稱（air_conditioner / water_heater / door_lock）
        description: 問題描述
    """
    new_id = f"MR-{len(MAINTENANCE_REQUESTS) + 1:03d}"
    MAINTENANCE_REQUESTS.append({
        "id": new_id, "room": room, "device": device,
        "description": description, "priority": "中", "status": "待處理",
    })
    return f"已建立維修請求 {new_id}：{room} 號房 {device} - {description}"


# === FastAPI REST API ===

rest_app = FastAPI(title="飯店設備管理 REST API")


@rest_app.get("/api/rooms/{room_id}")
def api_get_room(room_id: str):
    room = ROOMS.get(room_id)
    if not room:
        return {"error": f"找不到房間 {room_id}"}
    return {"room_id": room_id, **room}


@rest_app.get("/api/maintenance")
def api_list_maintenance():
    return [r for r in MAINTENANCE_REQUESTS if r["status"] == "待處理"]


class MaintenanceCreate(BaseModel):
    room: str
    device: str
    description: str


@rest_app.post("/api/maintenance")
def api_create_maintenance(req: MaintenanceCreate):
    new_id = f"MR-{len(MAINTENANCE_REQUESTS) + 1:03d}"
    entry = {"id": new_id, "room": req.room, "device": req.device,
             "description": req.description, "priority": "中", "status": "待處理"}
    MAINTENANCE_REQUESTS.append(entry)
    return {"id": new_id, "status": "已建立"}


# Mount MCP SSE
app = mcp.streamable_http_app()
