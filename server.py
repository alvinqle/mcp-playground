from fastmcp import FastMCP

from tools.gmail import list_emails, read_email, search_emails, send_email
from tools.calendar import create_event, list_calendars, list_events
from tools.drive import list_files, read_file, search_files

mcp = FastMCP("Google MCP Server")

# Gmail Tools
mcp.tool(list_emails)
mcp.tool(read_email)
mcp.tool(send_email)
mcp.tool(search_emails)

# Calendar Tools
mcp.tool(list_calendars)
mcp.tool(list_events)
mcp.tool(create_event)

# Drive Tools
mcp.tool(list_files)
mcp.tool(read_file)
mcp.tool(search_files)

if __name__ == "__main__":
    mcp.run()
