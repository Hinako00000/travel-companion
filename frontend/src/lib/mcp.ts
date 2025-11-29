import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { WebSocketClientTransport } from "@modelcontextprotocol/sdk/client/websocket.js";

const MCP_SERVER_URL = "ws://localhost:8080/mcp";

let client: Client | null = null;

export async function getMcpClient() {
    if (client) return client;

    const transport = new WebSocketClientTransport(new URL(MCP_SERVER_URL));
    client = new Client(
        {
            name: "travel-companion-ui",
            version: "1.0.0",
        },
        {
            capabilities: {},
        }
    );

    await client.connect(transport);
    return client;
}

export async function listTrips() {
    const client = await getMcpClient();
    const result = await client.callTool({
        name: "um_list_trips",
        arguments: {},
    });
    return result;
}

export async function getTripContext(tripId: string) {
    const client = await getMcpClient();
    const result = await client.callTool({
        name: "um_get_trip_context",
        arguments: { trip_id: tripId },
    });
    return result;
}

export async function getTripBudget(tripId: string) {
    const client = await getMcpClient();
    const result = await client.callTool({
        name: "um_get_trip_budget",
        arguments: { trip_id: tripId },
    });
    return result;
}

export async function getPreferences() {
    const client = await getMcpClient();
    const result = await client.callTool({
        name: "um_get_preferences",
        arguments: {},
    });
    return result;
}
