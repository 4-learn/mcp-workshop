import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["sop_server.py"],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("=== 可用 Tools ===")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")

            print("\n=== 查詢 wire-bond 站 SOP ===")
            result = await session.call_tool(
                "get_sop", arguments={"station": "wire-bond"}
            )
            print(result.content[0].text)

            print("\n=== 查詢 molding 常見錯誤 ===")
            result = await session.call_tool(
                "get_common_errors", arguments={"station": "molding"}
            )
            print(result.content[0].text)

            print('\n=== 搜尋關鍵字「拉力」 ===')
            result = await session.call_tool(
                "search_checkpoint", arguments={"keyword": "拉力"}
            )
            print(result.content[0].text)


asyncio.run(main())
