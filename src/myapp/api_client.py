import httpx


class APIClient:

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.clients: dict[str, httpx.AsyncClient] = {}

    async def get(
        self,
        base_url: str,
        endpoint: str = "",
        params: dict | None = None,
    ) -> dict:
        
        if base_url not in self.clients:
            self.clients[base_url] = httpx.AsyncClient(
                base_url = base_url,
                timeout = self.timeout,
            )

        client = self.clients[base_url]

        response = await client.get(
            endpoint,
            params=params,
        )

        response.raise_for_status()

        return response.json()

    async def close(self):

        for client in self.clients.values():
            await client.aclose()

        self.clients.clear()