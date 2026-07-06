import sys

print("--- ADK McpToolset import ---")
try:
    from google.adk.tools.mcp_tool import McpToolset
    print("OK: from google.adk.tools.mcp_tool import McpToolset")
except Exception as e:
    print("FAIL google.adk.tools.mcp_tool:", e)

try:
    from google.adk.tools import McpToolset
    print("OK: from google.adk.tools import McpToolset")
except Exception as e:
    print("FAIL google.adk.tools McpToolset:", e)

print()
print("--- ADK StdioConnectionParams ---")
try:
    from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
    print("OK: from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams")
except Exception as e:
    print("FAIL StdioConnectionParams:", e)

print()
print("--- mcp StdioServerParameters ---")
try:
    from mcp import StdioServerParameters
    print("OK: from mcp import StdioServerParameters")
except Exception as e:
    print("FAIL from mcp:", e)

try:
    from mcp.client.stdio import StdioServerParameters
    print("OK: from mcp.client.stdio import StdioServerParameters")
except Exception as e:
    print("FAIL from mcp.client.stdio:", e)

try:
    import mcp as _m
    print("mcp __file__:", _m.__file__)
    print("mcp dir:", [x for x in dir(_m) if not x.startswith('__')])
except Exception as e:
    print("mcp import failed:", e)
