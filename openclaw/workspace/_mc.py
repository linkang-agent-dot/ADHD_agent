import asyncio, json, sys
sys.stdout.reconfigure(encoding='utf-8')
from mcp import ClientSession
from mcp.client.sse import sse_client

async def main():
    async with sse_client('http://127.0.0.1:18080/sse') as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            tools = await session.list_tools()
            print("TOOLS:", [t.name for t in tools.tools])
            res = await session.call_tool('crawl_search', {
                'platform': 'xhs', 'store_type': 'json', 'keywords': '旅游'
            })
            for c in res.content:
                print("CONTENT TYPE:", getattr(c, 'type', None))
                txt = getattr(c, 'text', str(c))
                print(txt[:3000])

asyncio.run(main())
