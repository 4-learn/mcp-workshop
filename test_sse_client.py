import asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client


async def main():
    print("=== 透過 SSE 連線到遠端 Server ===")
    async with sse_client("http://localhost:8000/sse") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("可用 Tools：")
            for tool in tools.tools:
                print(f"  - {tool.name}")

            print("\n=== 查詢 101 號房 ===")
            result = await session.call_tool(
                "get_room_status", arguments={"room_id": "101"}
            )
            print(result.content[0].text)

            print("\n=== 列出維修請求 ===")
            result = await session.call_tool("list_maintenance_requests", arguments={})
            print(result.content[0].text)

            print("\n=== 回報新問題 ===")
            result = await session.call_tool(
                "report_issue",
                arguments={"room": "301", "device": "air_conditioner", "description": "冷氣不冷"},
            )
            print(result.content[0].text)


asyncio.run(main())
