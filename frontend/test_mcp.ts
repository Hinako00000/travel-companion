import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { WebSocketClientTransport } from "@modelcontextprotocol/sdk/client/websocket.js";
import WebSocket from "ws";

// Polyfill WebSocket for Node.js environment
(global as any).WebSocket = WebSocket;

async function main() {
    try {
        const transport = new WebSocketClientTransport(new URL("ws://localhost:8080/mcp"));
        const client = new Client(
            {
                name: "test-client",
                version: "1.0.0",
            },
            {
                capabilities: {},
            }
        );

        console.log("Connecting...");
        await client.connect(transport);
        console.log("Connected!");

        console.log("Listing tools...");
        const tools = await client.listTools();
        console.log("Tools:", JSON.stringify(tools, null, 2));

        await client.close();
    } catch (error) {
        console.error("Error:", error);
    }
}

main();
