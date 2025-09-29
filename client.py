import asyncio, ssl

HOST = "127.0.0.1"
PORT = 9999


async def async_input(prompt: str):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, input, prompt)


async def handle_server(reader):
    """Receive and print messages from the server."""
    try:
        while True:
            data = await reader.readline()
            if not data:
                print("\nServer closed the connection!")
                break
            print("\n" + data.decode(errors="replace").strip())
    except asyncio.CancelledError:
        pass


async def handle_user(writer):
    """Read user input and send to the server."""
    try:
        while True:
            msg = await async_input("You: ")
            if msg.lower() == "exit":
                writer.write(b"exit\n")
                await writer.drain()
                print("Disconnecting...")
                break
            writer.write(f"{msg}\n".encode())
            await writer.drain()
    except asyncio.CancelledError:
        pass


async def main():
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    reader, writer = await asyncio.open_connection(HOST, PORT, ssl=ctx)
    print("Connected to server.")

    task_server = asyncio.create_task(handle_server(reader))
    task_user = asyncio.create_task(handle_user(writer))

    # Wait until either task finishes
    done, pending = await asyncio.wait(
        [task_server, task_user], return_when=asyncio.FIRST_COMPLETED
    )

    for task in pending:
        task.cancel()

    writer.close()
    await writer.wait_closed()
    print("Connection closed.")


if __name__ == "__main__":
    asyncio.run(main())
