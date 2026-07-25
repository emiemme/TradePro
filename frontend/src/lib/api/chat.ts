import { apiFetch } from './config';

export interface ChatMessage {
    role: 'user' | 'assistant';
    content: string;
}

export async function sendChatMessage(message: string, symbol?: string, history: ChatMessage[] = []): Promise<string> {
    const data = await apiFetch<{ response: string }>('/chat/', {
        method: 'POST',
        body: JSON.stringify({
            message,
            symbol,
            history
        })
    });
    return data.response;
}
