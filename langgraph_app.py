"""
LangGraph + MCP 整合：半導體 SOP 查詢系統

Graph 結構：
  START → query_sop → check_errors → END

- query_sop Node：透過 MCP 查詢指定站點的 SOP
- check_errors Node：透過 MCP 查詢該站點的常見錯誤，跟 SOP 一起看
"""

import asyncio
from typing import Annotated, TypedDict

from langgraph.graph import StateGraph, START, END, add_messages
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# === MCP Client 包裝 ===

class MCPToolClient:
    def __init__(self, server_command: str, server_args: list[str]):
        self.server_params = StdioServerParameters(
            command=server_command,
            args=server_args,
        )

    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        async with stdio_client(self.server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(tool_name, arguments=arguments)
                return result.content[0].text


# === State 定義 ===

class SOPCheckState(TypedDict):
    station: str                                # 輸入：站點代碼（wire-bond, molding, final-test）
    sop_result: str                             # query_sop Node 寫入
    error_result: str                           # check_errors Node 寫入
    messages: Annotated[list, add_messages]      # 流程紀錄


# === MCP Client 實例 ===
sop_client = MCPToolClient("python", ["sop_server.py"])


# === Node 定義 ===

async def query_sop(state: SOPCheckState) -> dict:
    """查詢 SOP Node：透過 MCP 取得站點的標準作業程序"""
    station = state["station"]
    result = await sop_client.call_tool("get_sop", {"station": station})
    return {
        "sop_result": result,
        "messages": [f"📋 已查詢 {station} 站 SOP"],
    }


async def check_errors(state: SOPCheckState) -> dict:
    """查詢常見錯誤 Node：透過 MCP 取得該站點容易出什麼問題"""
    station = state["station"]
    result = await sop_client.call_tool("get_common_errors", {"station": station})
    return {
        "error_result": result,
        "messages": [f"⚠ 已查詢 {station} 站常見錯誤"],
    }


# === 建構 Graph ===
# START → query_sop → check_errors → END

graph = StateGraph(SOPCheckState)

graph.add_node("query_sop", query_sop)
graph.add_node("check_errors", check_errors)

graph.add_edge(START, "query_sop")
graph.add_edge("query_sop", "check_errors")
graph.add_edge("check_errors", END)

app = graph.compile()


# === 執行測試 ===
if __name__ == "__main__":

    async def main():
        print("=== LangGraph + MCP 整合測試：半導體 SOP 查詢 ===\n")

        result = await app.ainvoke({
            "station": "wire-bond",
            "messages": [],
        })

        print("--- 流程紀錄 ---")
        for msg in result["messages"]:
            print(f"  {msg}")

        print(f"\n--- SOP ---\n{result['sop_result']}")
        print(f"\n--- 常見錯誤 ---\n{result['error_result']}")

    asyncio.run(main())
