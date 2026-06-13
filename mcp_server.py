import asyncio
import mcp.server.stdio
from mcp.server import Server
from mcp.types import Tool, TextContent, CallToolResult
from vesper_engine import generate_context_packet

app = Server("vesper")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="vesper_search",
            description="Searches a local directory of Markdown files using TF-IDF and returns highly relevant, context-engineered text blocks formatted in XML. Use this tool whenever the user asks you to read or summarize information from their local notes.",
            inputSchema={
                "type": "object",
                "properties": {
                    "directory_path": {
                        "type": "string",
                        "description": "The absolute path to the directory containing Markdown (.md) files."
                    },
                    "query": {
                        "type": "string",
                        "description": "The search query to match against the notes (e.g., 'Character magic rules')."
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Optional: Number of context blocks to return. Defaults to 5."
                    }
                },
                "required": ["directory_path", "query"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> CallToolResult:
    if name != "vesper_search":
        raise ValueError(f"Unknown tool: {name}")

    directory_path = arguments.get("directory_path")
    query = arguments.get("query")
    top_k = arguments.get("top_k", 5)

    if not directory_path or not query:
        raise ValueError("Missing required arguments: directory_path, query")

    packet_xml, results_meta, error_msg = generate_context_packet(directory_path, query, top_k)

    if error_msg:
        return CallToolResult(
            content=[TextContent(type="text", text=f"Error: {error_msg}")]
        )

    return CallToolResult(
        content=[TextContent(type="text", text=packet_xml)]
    )

async def main():
    # Use standard stdio for MCP server transport
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
