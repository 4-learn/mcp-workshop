from mcp.server.fastmcp import FastMCP

mcp = FastMCP("寵物資料卡")


@mcp.tool()
def get_pet_name() -> str:
    """回傳寵物的名字。"""
    return "咪咪"


@mcp.tool()
def get_pet_type() -> str:
    """回傳寵物的種類。"""
    return "橘貓"


if __name__ == "__main__":
    mcp.run()
