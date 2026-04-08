import asyncio
from dotenv import load_dotenv
load_dotenv()
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

gemini_client = genai.Client()


async def main():
    server_params = StdioServerParameters(command="python", args=["food_safety_server.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            mcp_tools = await session.list_tools()
            gemini_tools = [
                types.FunctionDeclaration(
                    name=t.name, description=t.description, parameters=t.inputSchema,
                ) for t in mcp_tools.tools
            ]

            response = gemini_client.models.generate_content(
                model="gemini-2.0-flash",
                contents="line-B 的溫度紀錄如何？有異常嗎？",
                config=types.GenerateContentConfig(
                    tools=[types.Tool(function_declarations=gemini_tools)],
                ),
            )

            for part in response.candidates[0].content.parts:
                if part.function_call:
                    fc = part.function_call
                    print(f"Gemini 決定呼叫：{fc.name}")
                    print(f"參數：{dict(fc.args)}")
                    result = await session.call_tool(fc.name, arguments=dict(fc.args))
                    print(f"MCP 回傳：\n{result.content[0].text}\n")


asyncio.run(main())
