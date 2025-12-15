import asyncio
import pproxy.server

async def main():
    # SOCKS5 proxy with credentials (username: 'proxyuser', password: 'proxypass123')
    # Listens on port 1080 - configure this in Koyeb service settings to expose TCP port 1080
    await pproxy.server.serve_forever('socks5://0.0.0.0:1080 -u proxyuser -p proxypass123')

if __name__ == '__main__':
    asyncio.run(main())
