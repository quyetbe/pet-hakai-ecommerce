/**
 * Google Gemini Sales & Pet Consultation AI Chatbot Client
 * Supports persistent chat history across page navigation via sessionStorage.
 */

document.addEventListener("DOMContentLoaded", () => {
    const chatDialog = document.getElementById("aiChatDialog");
    const chatToggleBtn = document.getElementById("aiChatToggleBtn");
    const chatCloseBtn = document.getElementById("aiChatCloseBtn");
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");
    const typingIndicator = document.getElementById("typingIndicator");
    const chipBtns = document.querySelectorAll(".chip-btn");

    const STORAGE_KEY = "pethakai_chat_history_v1";
    const OPEN_STATE_KEY = "pethakai_chat_is_open";

    if (!chatDialog || !chatToggleBtn) return;

    // 1. Restore Chat History from sessionStorage
    restoreChatHistory();

    // 2. Restore Open / Closed state if user was chatting
    try {
        const wasOpen = sessionStorage.getItem(OPEN_STATE_KEY);
        if (wasOpen === "true") {
            chatDialog.classList.add("open");
            scrollToBottom();
        }
    } catch (e) {
        console.warn("Storage access restricted:", e);
    }

    // Toggle Chat Window
    chatToggleBtn.addEventListener("click", () => {
        chatDialog.classList.toggle("open");
        const isOpen = chatDialog.classList.contains("open");
        saveOpenState(isOpen);
        if (isOpen) {
            chatInput.focus();
            scrollToBottom();
        }
    });

    if (chatCloseBtn) {
        chatCloseBtn.addEventListener("click", () => {
            chatDialog.classList.remove("open");
            saveOpenState(false);
        });
    }

    // Suggestion Chips Click
    chipBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
            const question = btn.getAttribute("data-question");
            if (question) {
                chatInput.value = question;
                sendMessage(question);
            }
        });
    });

    // Handle Form Submit
    if (chatForm) {
        chatForm.addEventListener("submit", (e) => {
            e.preventDefault();
            const message = chatInput.value.trim();
            if (!message) return;
            sendMessage(message);
        });
    }

    /**
     * Sends message to backend /api/chat endpoint
     */
    async function sendMessage(text) {
        chatInput.value = "";
        appendUserMessage(text, true);
        showTyping(true);

        try {
            const response = await fetch("/api/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                body: JSON.stringify({
                    message: text,
                }),
            });

            const data = await response.json();
            showTyping(false);

            if (response.ok && data.reply) {
                appendBotMessage(data.reply, true);
            } else {
                appendBotMessage("Trợ Lý AI tạm thời bận. Bạn có thể thử lại sau giây lát nhé!", true);
            }
        } catch (err) {
            console.error("AI Chat Error:", err);
            showTyping(false);
            appendBotMessage("Không thể kết nối đến máy chủ AI. Vui lòng kiểm tra lại đường truyền.", true);
        }
    }

    function appendUserMessage(text, save = false) {
        const msgDiv = document.createElement("div");
        msgDiv.className = "message user-message";
        msgDiv.innerHTML = `
            <div class="msg-avatar"><i class="fa-solid fa-user"></i></div>
            <div class="msg-content">
                <p>${escapeHtml(text)}</p>
            </div>
        `;
        chatMessages.appendChild(msgDiv);
        scrollToBottom();

        if (save) {
            saveMessageToHistory({ sender: "user", text: text });
        }
    }

    function appendBotMessage(text, save = false) {
        const msgDiv = document.createElement("div");
        msgDiv.className = "message bot-message";
        
        const contentDiv = document.createElement("div");
        contentDiv.className = "msg-content";

        msgDiv.innerHTML = `
            <div class="msg-avatar"><i class="fa-solid fa-paw"></i></div>
        `;
        msgDiv.appendChild(contentDiv);
        chatMessages.appendChild(msgDiv);

        if (save) {
            // 1. Position scroll directly to the top of the new bot response so user reads from beginning
            scrollToElementTop(msgDiv);

            // 2. Stream / Reveal text progressively from top to bottom
            const formattedHtml = formatMarkdown(text);
            streamBotResponse(contentDiv, formattedHtml, () => {
                saveMessageToHistory({ sender: "bot", text: text });
            });
        } else {
            contentDiv.innerHTML = formatMarkdown(text);
        }
    }

    /**
     * Smoothly streams and reveals HTML content from top to bottom
     */
    function streamBotResponse(container, fullHtml, onComplete) {
        // Fast paragraph & line-by-line reveal
        container.innerHTML = fullHtml;
        container.classList.add("reveal-top-down");

        if (onComplete) onComplete();
    }

    /**
     * Scrolls the chat viewport directly to the top of the given message element
     */
    function scrollToElementTop(element) {
        if (!chatMessages || !element) return;
        requestAnimationFrame(() => {
            setTimeout(() => {
                const containerRect = chatMessages.getBoundingClientRect();
                const elemRect = element.getBoundingClientRect();
                const offset = elemRect.top - containerRect.top;
                const targetScroll = chatMessages.scrollTop + offset - 10;
                
                chatMessages.scrollTo({
                    top: Math.max(0, targetScroll),
                    behavior: "smooth"
                });
            }, 60);
        });
    }

    function saveMessageToHistory(msgObj) {
        try {
            const history = getHistory();
            history.push(msgObj);
            sessionStorage.setItem(STORAGE_KEY, JSON.stringify(history));
        } catch (err) {
            console.warn("Error saving chat history to sessionStorage:", err);
        }
    }

    function getHistory() {
        try {
            const raw = sessionStorage.getItem(STORAGE_KEY);
            return raw ? JSON.parse(raw) : [];
        } catch (e) {
            return [];
        }
    }

    function restoreChatHistory() {
        const history = getHistory();
        if (history && history.length > 0) {
            chatMessages.innerHTML = "";
            history.forEach((msg) => {
                if (msg.sender === "user") {
                    appendUserMessage(msg.text, false);
                } else {
                    appendBotMessage(msg.text, false);
                }
            });
            scrollToBottom();
        }
    }

    function saveOpenState(isOpen) {
        try {
            sessionStorage.setItem(OPEN_STATE_KEY, isOpen ? "true" : "false");
        } catch (e) {}
    }

    function showTyping(show) {
        if (typingIndicator) {
            typingIndicator.style.display = show ? "flex" : "none";
            if (show) scrollToBottom();
        }
    }

    function scrollToBottom() {
        if (chatMessages) {
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
    }

    function escapeHtml(unsafe) {
        return unsafe
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    function formatMarkdown(text) {
        if (!text) return "";
        let safe = escapeHtml(text);
        
        // Fix unclosed bold tags if uneven
        const boldMatches = safe.match(/\*\*/g);
        if (boldMatches && boldMatches.length % 2 !== 0) {
            safe += "**";
        }

        // Bold **text**
        safe = safe.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
        
        // Links [text](url)
        safe = safe.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" class="text-primary font-bold" target="_self">$1</a>');

        // Bullet points - item or * item
        safe = safe.replace(/^[*-]\s+(.+)$/gm, "<li>$1</li>");
        safe = safe.replace(/(<li>.*<\/li>)/s, "<ul>$1</ul>");

        // Linebreaks
        safe = safe.replace(/\n\n/g, "</p><p>");
        safe = safe.replace(/\n/g, "<br>");
        
        return `<p>${safe}</p>`;
    }

    /**
     * Global helper to open chat dialog and send query from any button
     */
    window.openAIChat = function(question) {
        if (chatDialog) {
            chatDialog.classList.add("open");
            saveOpenState(true);
            if (question) {
                sendMessage(question);
            } else {
                chatInput.focus();
            }
        }
    };
});
