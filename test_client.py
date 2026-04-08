import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["food_safety_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("=== 可用 Tools ===")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            print("\n=== 查詢 line-B ===")
            result = await session.call_tool(
                "get_line_status",
                arguments={"line_id": "line-B"},
            )
            print(result.content[0].text)

            print("\n=== 目前所有警報 ===")
            result = await session.call_tool("list_alerts", arguments={})
            print(result.content[0].text)

            print("\n=== line-C 溫度紀錄 ===")
            result = await session.call_tool(
                "get_temperature_log",
                arguments={"line_id": "line-C"},
            )
            print(result.content[0].text)


asyncio.run(main())
