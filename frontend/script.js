const API_URL = 'http://localhost:8000';
let currentUserEmail = '';
let isAwaitingEmail = false;

function startChat() {
    document.getElementById('loginSection').style.display = 'none';
    document.getElementById('chatSection').style.display = 'block';
    document.getElementById('messageInput').focus();
    
    // Bot asks for email
    setTimeout(() => {
        addMessage("Hi! I'm here to help with your homeowners insurance. To get started, could you please provide your email address?", 'bot');
        isAwaitingEmail = true;
    }, 500);
}

function logout() {
    currentUserEmail = '';
    isAwaitingEmail = false;
    document.getElementById('loginSection').style.display = 'block';
    document.getElementById('chatSection').style.display = 'none';
    document.getElementById('welcomeMessage').style.display = 'none';
    document.getElementById('chatMessages').innerHTML = '';
}

function isValidEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('messageInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessage(message, 'user');
    input.value = '';
    
    // Check if we're waiting for email
    if (isAwaitingEmail && !currentUserEmail) {
        if (isValidEmail(message)) {
            // Show typing indicator while verifying
            const typingId = showTypingIndicator();
            const sendButton = document.querySelector('.chat-input-container button');
            sendButton.disabled = true;
            
            try {
                // Verify email exists in database
                const response = await fetch(`${API_URL}/my-policy/${message}`);
                
                removeTypingIndicator(typingId);
                sendButton.disabled = false;
                
                if (response.ok) {
                    currentUserEmail = message;
                    isAwaitingEmail = false;
                    
                    // Show welcome message
                    const welcomeDiv = document.getElementById('welcomeMessage');
                    welcomeDiv.textContent = `Signed in as: ${message}`;
                    welcomeDiv.style.display = 'block';
                    
                    addMessage("Great! I've pulled up your account. How can I help you today?", 'bot');
                } else {
                    addMessage("I couldn't find an account with that email. Please check your email and try again, or contact support if you need assistance.", 'bot');
                }
            } catch (error) {
                removeTypingIndicator(typingId);
                sendButton.disabled = false;
                addMessage("Unable to verify your email. Please make sure the server is running.", 'error');
            }
            return;
        } else {
            addMessage("That doesn't look like a valid email. Could you please provide your email address?", 'bot');
            return;
        }
    }
    
    // Check if user has provided email
    if (!currentUserEmail) {
        addMessage("I need your email address to look up your policy. Could you please provide it?", 'bot');
        isAwaitingEmail = true;
        return;
    }
    
    // Show typing indicator
    const typingId = showTypingIndicator();
    
    // Disable send button
    const sendButton = document.querySelector('.chat-input-container button');
    sendButton.disabled = true;
    
    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                customer_email: currentUserEmail
            })
        });
        
        const data = await response.json();
        
        // Remove typing indicator
        removeTypingIndicator(typingId);
        
        if (response.ok) {
            addMessage(data.response, 'bot');
        } else {
            addMessage(data.detail || 'Sorry, something went wrong. Please try again.', 'error');
        }
    } catch (error) {
        removeTypingIndicator(typingId);
        addMessage('Unable to connect to the server. Please check if the server is running.', 'error');
    } finally {
        sendButton.disabled = false;
        input.focus();
    }
}

function addMessage(text, type) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    
    if (type === 'error') {
        messageDiv.className = 'message bot-message';
        messageDiv.innerHTML = `
            <div class="error-message">
                <p>${text}</p>
            </div>
        `;
    } else {
        messageDiv.className = `message ${type}-message`;
        messageDiv.innerHTML = `
            <div class="message-content">
                <p>${formatMessage(text)}</p>
            </div>
        `;
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatMessage(text) {
    // Convert **bold** to <strong>
    text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    // Convert line breaks
    text = text.replace(/\n/g, '<br>');
    return text;
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message bot-message';
    typingDiv.id = 'typing-indicator-' + Date.now();
    typingDiv.innerHTML = `
        <div class="typing-indicator">
            Typing...
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return typingDiv.id;
}

function removeTypingIndicator(id) {
    const typingDiv = document.getElementById(id);
    if (typingDiv) {
        typingDiv.remove();
    }
}
