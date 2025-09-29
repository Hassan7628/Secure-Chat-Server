# Secure Chat Server with Python (Asyncio + SSL)

This project is a simple chat server and client implemented using Python’s `asyncio` library, with SSL encryption for secure communication. The server allows clients to connect, chat, and broadcast messages securely over the network.

## Requirements

* Python 3.7+
* OpenSSL (to generate SSL certificates)

## Setup

### 1. Create SSL Certificates

Before running the server, you need to generate SSL certificates for encryption.

1. **Create a `certs` folder** in the root directory:

   ```bash
   mkdir certs
   ```

2. **Generate a self-signed certificate** and private key using OpenSSL:

   ```bash
   openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout certs/server.key -out certs/server.crt
   ```

   This will create two files in the `certs` folder: `server.crt` (certificate) and `server.key` (private key).

   **Note**: Since this is a self-signed certificate, clients may get a security warning when connecting. You can bypass this in the client configuration for testing purposes.

### 2. Server

The server will listen for incoming secure connections on `127.0.0.1:9999`.

* **Run the server** with the following command:

  ```bash
  python server.py
  ```

  This will start the server and listen for incoming connections.

### 3. Client

The client connects to the server securely using SSL encryption.

* **Run the client** with the following command:

  ```bash
  python client.py
  ```

  You’ll be prompted to enter a nickname and start chatting. Type `exit` to disconnect.

## How It Works

1. **Server:**

   * The server listens for incoming SSL-secured connections.
   * Clients must enter a unique nickname to join the chat.
   * It maintains a message buffer and broadcasts messages to all connected clients.
   * It tracks connected clients using a dictionary: `nicknames = {nickname: writer}`.

2. **Client:**

   * The client connects to the server securely.
   * Messages from the server (e.g., user joins or leaves) are displayed to the client.
   * The client can send messages to the server, which will then be broadcasted to all other connected clients.

## Example Usage

1. **Run the server:**

   ```bash
   python server.py
   ```

   Output:

   ```
   Server started on 127.0.0.1:9999
   ```

2. **Run one or more clients:**

   ```bash
   python client.py
   ```

   Client will ask for a nickname:

   ```
   Please Enter Your Nickname:
   ```

3. **Chat:**

   * Type your message and press Enter.
   * Messages are broadcast to all connected clients.

4. **Exit the chat:**

   Type `exit` and press Enter.

## Notes

* The server and client use SSL encryption to ensure secure communication.
* This is a basic chat server, and it is not production-ready.
* Clients should verify the server's certificate when in production, instead of bypassing certificate verification.

## Troubleshooting

* If you encounter issues with the SSL certificate (especially in the client), make sure you are using valid certificates and adjust the client settings for testing.