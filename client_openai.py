import asyncio
import json
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

openai_client = OpenAI()


async def main():
    server_params = StdioServerParameters(command="python", args=["food_safety_server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            mcp_tools = await session.list_tools()
            openai_tools = [
                {"type": "function", "function": {
                    "name": t.name, "description": t.description,
                    "parameters": t.inputSchema,
                }} for t in mcp_tools.tools
            ]

            messages = [
                {"role": "system", "content": "你是食品產線監控助手，使用提供的工具回答問題。"},
                {"role": "user", "content": "目前有哪些產線有警報？"},
            ]

            response = openai_client.chat.completions.create(
                model="gpt-4o-mini", messages=messages, tools=openai_tools,
            )

            for tc in response.choices[0].message.tool_calls:
                print(f"OpenAI 決定呼叫：{tc.function.name}")
                result = await session.call_tool(
                    tc.function.name, arguments=json.loads(tc.function.arguments),
                )
                print(f"MCP 回傳：\n{result.content[0].text}\n")


asyncio.run(main())
