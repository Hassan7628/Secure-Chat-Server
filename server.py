import asyncio, ssl
from collections import deque

HOST = "127.0.0.1"
PORT = 9999

# Global state
nicknames = {}  # {nickname: writer}
messages = deque(maxlen=1000)  # chat messages buffer


async def broadcast(message, exclude_writer=None):
    """Send message to all connected clients except exclude_writer"""
    for nickname, w in list(nicknames.items()):  # snapshot to avoid dict change issues
        if w != exclude_writer:
            try:
                w.write(f"{message}\n".encode())
                await w.drain()
            except Exception:
                # client probably disconnected
                del nicknames[nickname]


async def handle_client(reader, writer):
    addr = writer.get_extra_info("peername")
    writer.write(b"Please Enter Your Nickname:\n")
    await writer.drain()

    nn = (await reader.readline()).decode(errors="replace").strip()

    if not nn or nn in nicknames or len(nn) > 32:
        writer.write(b"Nickname invalid or taken. Disconnecting.\n")
        await writer.drain()
        writer.close()
        await writer.wait_closed()
        return

    nicknames[nn] = writer
    print(f"{nn} connected from {addr}")

    writer.write(b"Connection formed. Type 'exit' to disconnect.\n")
    await writer.drain()

    # Send existing messages to the new client
    for msg in messages:
        writer.write(f"{msg}\n".encode())
        await writer.drain()

    # Announce new join
    join_msg = f"*** {nn} has joined the chat ***"
    messages.append(join_msg)
    await broadcast(join_msg, exclude_writer=None)

    try:
        while True:
            data = await reader.readline()
            if not data:
                break

            msg = data.decode(errors="replace").strip()
            print(f"{nn}: {msg}")

            if msg.lower() == "exit":
                break

            # broadcast message to others
            formatted = f"{nn}: {msg}"
            messages.append(formatted)
            await broadcast(formatted, exclude_writer=writer)

    except asyncio.IncompleteReadError:
        pass
    finally:
        print(f"{nn} disconnected.")
        del nicknames[nn]
        writer.close()
        await writer.wait_closed()

        leave_msg = f"*** {nn} has left the chat ***"
        messages.append(leave_msg)
        await broadcast(leave_msg, exclude_writer=None)

        # Clear history if no clients remain
        if not nicknames:
            messages.clear()


async def main():
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(certfile="certs/server.crt", keyfile="certs/server.key")

    server = await asyncio.start_server(handle_client, HOST, PORT, ssl=ctx)
    print(f"Server started on {HOST}:{PORT}")
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
