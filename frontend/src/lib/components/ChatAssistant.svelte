<script>
    import { sendChatMessage } from '$lib/api/chat';
    import { tick } from 'svelte';

    export let currentSymbol = '';

    let isOpen = false;
    let userInput = '';
    let messages = [
        { role: 'assistant', content: 'Ciao! Sono il tuo assistente TradePro. Chiedimi pure spiegazioni sugli indicatori o analisi sui titoli.' }
    ];
    let isLoading = false;
    let chatContainer;

    async function handleSubmit() {
        if (!userInput.trim() || isLoading) return;

        const userMsg = userInput;
        userInput = '';
        messages = [...messages, { role: 'user', content: userMsg }];
        isLoading = true;

        await scrollToBottom();

        try {
            // Mandiamo la cronologia (esclusi i messaggi di sistema se presenti)
            const response = await sendChatMessage(userMsg, currentSymbol, messages.slice(-5, -1));
            messages = [...messages, { role: 'assistant', content: response }];
        } catch (error) {
            messages = [...messages, { role: 'assistant', content: 'Ops, qualcosa è andato storto con la connessione locale.' }];
        } finally {
            isLoading = false;
            await scrollToBottom();
        }
    }

    async function scrollToBottom() {
        await tick();
        if (chatContainer) {
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
    }

    function toggleChat() {
        isOpen = !isOpen;
        if (isOpen) scrollToBottom();
    }
</script>

<div class="chat-widget" class:open={isOpen}>
    {#if isOpen}
        <div class="chat-window">
            <div class="chat-header">
                <div class="flex items-center gap-2">
                    <div class="status-dot"></div>
                    <span>TradePro AI Assistant {currentSymbol ? `(${currentSymbol})` : ''}</span>
                </div>
                <button class="close-btn" on:click={toggleChat}>✕</button>
            </div>
            
            <div class="messages" bind:this={chatContainer}>
                {#each messages as msg}
                    <div class="message" class:user={msg.role === 'user'}>
                        <div class="message-content">
                            {msg.content}
                        </div>
                    </div>
                {/each}
                {#if isLoading}
                    <div class="message assistant">
                        <div class="typing-indicator">
                            <span></span><span></span><span></span>
                        </div>
                    </div>
                {/if}
            </div>

            <form class="input-area" on:submit|preventDefault={handleSubmit}>
                <input 
                    type="text" 
                    placeholder="Chiedi all'AI..." 
                    bind:value={userInput}
                />
                <button type="submit" disabled={isLoading}>
                    <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                        <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 7z" />
                    </svg>
                </button>
            </form>
        </div>
    {/if}

    <button class="toggle-btn" on:click={toggleChat} title="Parla con l'assistente AI">
        {#if isOpen}
            ✕
        {:else}
            <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
                <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z" />
            </svg>
        {/if}
    </button>
</div>

<style>
    .chat-widget {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        z-index: 1000;
        display: flex;
        flex-direction: column;
        align-items: flex-end;
    }

    .toggle-btn {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: #ff7f00;
        color: white;
        border: none;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        transition: transform 0.3s;
    }

    .toggle-btn:hover { transform: scale(1.05); }

    .chat-window {
        width: 350px;
        height: 500px;
        background: #1a1a1a;
        border: 1px solid #333;
        border-radius: 12px;
        display: flex;
        flex-direction: column;
        overflow: hidden;
        margin-bottom: 1rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.5);
    }

    .chat-header {
        background: #222;
        padding: 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #333;
        font-weight: bold;
        color: #ff7f00;
    }

    .status-dot { width: 8px; height: 8px; background: #00cc00; border-radius: 50%; }

    .messages {
        flex: 1;
        overflow-y: auto;
        padding: 1rem;
        display: flex;
        flex-direction: column;
        gap: 1rem;
    }

    .message { max-width: 85%; align-self: flex-start; }
    .message.user { align-self: flex-end; }

    .message-content {
        padding: 0.75rem 1rem;
        border-radius: 12px;
        background: #2a2a2a;
        color: #eee;
        font-size: 0.9rem;
        line-height: 1.4;
        white-space: pre-wrap;
    }

    .message.user .message-content {
        background: #ff7f00;
        color: white;
    }

    .input-area {
        padding: 1rem;
        border-top: 1px solid #333;
        display: flex;
        gap: 0.5rem;
        background: #222;
    }

    input {
        flex: 1;
        background: #111;
        border: 1px solid #333;
        color: white;
        padding: 0.5rem 0.75rem;
        border-radius: 8px;
        outline: none;
    }

    input:focus { border-color: #ff7f00; }

    button[type="submit"] {
        background: transparent;
        border: none;
        color: #ff7f00;
        cursor: pointer;
    }

    button:disabled { color: #555; }

    .close-btn { background: transparent; border: none; color: #888; cursor: pointer; }

    /* Typing Indicator */
    .typing-indicator { display: flex; gap: 4px; padding: 4px; }
    .typing-indicator span {
        width: 6px; height: 6px; background: #888; border-radius: 50%;
        animation: bounce 1.4s infinite ease-in-out;
    }
    .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
    .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }
    @keyframes bounce { 0%, 80%, 100% { transform: scale(0); } 40% { transform: scale(1); } }
</style>
