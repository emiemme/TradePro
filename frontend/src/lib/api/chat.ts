const API_BASE = '/api/v1/chat';

export interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

export async function sendChatMessage(message: string, symbol?: string, history: ChatMessage[] = []): Promise<string> {
    const response = await fetch(`${API_BASE}/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            message,
            symbol,
            history
        })
    });

    if (!response.ok) {
        throw new Error('Failed to send message to AI assistant');
    }

    const data = await response.json();
    return data.response;
}
