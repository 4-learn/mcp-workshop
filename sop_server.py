import json
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("半導體 SOP 查詢系統")

DATA_PATH = Path(__file__).parent / "sop_database.json"


def _load_sops() -> list[dict]:
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)["sops"]


@mcp.tool()
def get_sop(station: str) -> str:
    """查詢指定站點的完整 SOP，包含步驟和檢查項目。

    Args:
        station: 站點代碼，例如 'wire-bond', 'molding', 'final-test'
    """
    sops = _load_sops()
    match = next((s for s in sops if s["station"] == station), None)

    if not match:
        stations = [s["station"] for s in sops]
        return f"找不到站點 {station}，可查詢站點：{', '.join(stations)}"

    steps = "\n".join(f"  {i+1}. {s}" for i, s in enumerate(match["steps"]))
    checks = "\n".join(f"  ✓ {c}" for c in match["checkpoints"])
    return f"📋 {match['name']} 標準作業程序\n\n步驟：\n{steps}\n\n檢查項目：\n{checks}"


@mcp.tool()
def get_common_errors(station: str) -> str:
    """查詢指定站點的常見錯誤與原因。

    Args:
        station: 站點代碼，例如 'wire-bond', 'molding', 'final-test'
    """
    sops = _load_sops()
    match = next((s for s in sops if s["station"] == station), None)

    if not match:
        return f"找不到站點 {station}"

    errors = "\n".join(f"  {i+1}. {e}" for i, e in enumerate(match["common_errors"]))
    return f"⚠ {match['name']} 常見錯誤：\n{errors}"


@mcp.tool()
def search_checkpoint(keyword: str) -> str:
    """用關鍵字搜尋哪些站點有相關檢查項目。

    Args:
        keyword: 搜尋關鍵字，例如 '溫度', '拉力', '良率'
    """
    sops = _load_sops()
    results = []
    for s in sops:
        for cp in s["checkpoints"]:
            if keyword in cp:
                results.append(f"  [{s['station']}] {s['name']}：{cp}")

    if not results:
        return f"找不到包含「{keyword}」的檢查項目"
    return f"找到 {len(results)} 個相關站點：\n" + "\n".join(results)


if __name__ == "__main__":
    mcp.run()
