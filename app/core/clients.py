import httpx

ig_client: httpx.AsyncClient | None = None
dify_client: httpx.AsyncClient | None = None


async def init_clients():
    global ig_client, dify_client
    ig_client = httpx.AsyncClient(timeout=30.0)
    dify_client = httpx.AsyncClient(
        timeout=httpx.Timeout(connect=10.0, read=120.0, write=10.0, pool=10.0)
    )


async def close_clients():
    if ig_client:
        await ig_client.aclose()
    if dify_client:
        await dify_client.aclose()
