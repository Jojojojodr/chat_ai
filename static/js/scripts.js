let sessionId = null;
let isWaitingForResponse = false;

window.onload = function ()
{
    createNewSession();
};

async function createNewSession()
{
    try
    {
        const response = await fetch('/api/new_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const data = await response.json();
        sessionId = data.session_id;
        console.log('New session created:', sessionId);

    } catch (error)
    {
        console.error('Error creating session:', error);
        addSystemMessage('Error: Could not connect to server');
    }
}

async function sendMessage(event)
{
    event.preventDefault();

    if (isWaitingForResponse) return;

    const input = document.getElementById('messageInput');
    const message = input.value.trim();

    if (!message || !sessionId) return;

    addMessage('user', message);
    input.value = '';

    showTyping(true);
    isWaitingForResponse = true;
    document.getElementById('sendBtn').disabled = true;

    try
    {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (message.toLowerCase().startsWith('/export') && response.headers.get('Content-Disposition'))
        {
            const contentDisposition = response.headers.get('Content-Disposition');
            const filenameMatch = contentDisposition.match(/filename=(.+)/);
            const downloadFilename = filenameMatch ? filenameMatch[1] : 'chat_history.txt';

            const contentLength = response.headers.get('Content-Length');
            const fileSize = contentLength ? parseInt(contentLength) : 0;
            let sizeStr = `${fileSize} bytes`;
            if (fileSize >= 1024)
            {
                sizeStr = `${(fileSize / 1024).toFixed(1)} KB`;
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const downloadLink = document.createElement('a');
            downloadLink.href = url;
            downloadLink.download = downloadFilename;
            downloadLink.style.display = 'none';
            document.body.appendChild(downloadLink);
            downloadLink.click();
            document.body.removeChild(downloadLink);
            window.URL.revokeObjectURL(url);

            addSystemMessage(`Chat history downloaded: ${downloadFilename} (${sizeStr})`);
            return;
        }

        const data = await response.json();

        if (data.error)
        {
            addSystemMessage('Error: ' + data.error);
        } else
        {
            if (data.is_command)
            {
                addSystemMessage(data.response);

                if (data.is_download && data.download_url)
                {
                    const downloadLink = document.createElement('a');
                    downloadLink.href = data.download_url;
                    downloadLink.download = data.filename;
                    downloadLink.style.display = 'none';
                    document.body.appendChild(downloadLink);
                    downloadLink.click();
                    document.body.removeChild(downloadLink);
                }
            } else
            {
                addMessage('ai', data.response);
            }
        }

    } catch (error)
    {
        console.error('Error sending message:', error);
        addSystemMessage('Error: Could not send message');
    } finally
    {
        showTyping(false);
        isWaitingForResponse = false;
        document.getElementById('sendBtn').disabled = false;
        input.focus();
    }
}

function addMessage(sender, content)
{
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;

    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'avatar';
    avatarDiv.textContent = sender === 'user' ? 'You' : '🤖';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;

    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);

    scrollToBottom();
}

function addSystemMessage(content)
{
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message system';

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = content.replace(/\n/g, '<br>');

    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);

    scrollToBottom();
}

function showTyping(show)
{
    const typingIndicator = document.getElementById('typingIndicator');
    typingIndicator.style.display = show ? 'block' : 'none';
    if (show) scrollToBottom();
}

function scrollToBottom()
{
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

async function clearChat()
{
    if (!sessionId) return;

    try
    {
        const response = await fetch('/api/clear_history', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId
            })
        });

        const data = await response.json();

        if (data.success)
        {
            document.getElementById('chatMessages').innerHTML = `
                <div class="message system">
                    <div class="message-content">
                        Chat history cleared! Starting fresh conversation.
                    </div>
                </div>
            `;
        }

    } catch (error)
    {
        console.error('Error clearing chat:', error);
        addSystemMessage('Error: Could not clear chat');
    }
}

async function changePersonality()
{
    if (!sessionId) return;

    const select = document.getElementById('personalitySelect');
    const personality = select.value;

    try
    {
        const response = await fetch('/api/change_prompt', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                prompt_type: personality
            })
        });

        const data = await response.json();

        if (data.success)
        {
            addSystemMessage(data.message); 
        }

    } catch (error)
    {
        console.error('Error changing personality:', error);
        addSystemMessage('Error: Could not change personality');
    }
}

async function exportHistory()
{
    if (!sessionId) return;

    const filename = prompt('Enter filename (optional):') || null;
    const format = confirm('Export as text file? (Cancel for JSON format)') ? 'text' : 'json';

    try
    {
        const response = await fetch('/api/export_history', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                filename: filename,
                format: format
            })
        });

        if (response.headers.get('Content-Disposition'))
        {
            const contentDisposition = response.headers.get('Content-Disposition');
            const filenameMatch = contentDisposition.match(/filename=(.+)/);
            const downloadFilename = filenameMatch ? filenameMatch[1] : 'chat_history.txt';

            const contentLength = response.headers.get('Content-Length');
            const fileSize = contentLength ? parseInt(contentLength) : 0;
            let sizeStr = `${fileSize} bytes`;
            if (fileSize >= 1024)
            {
                sizeStr = `${(fileSize / 1024).toFixed(1)} KB`;
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const downloadLink = document.createElement('a');
            downloadLink.href = url;
            downloadLink.download = downloadFilename;
            downloadLink.style.display = 'none';
            document.body.appendChild(downloadLink);
            downloadLink.click();
            document.body.removeChild(downloadLink);
            window.URL.revokeObjectURL(url);

            addSystemMessage(`Chat history downloaded: ${downloadFilename} (${sizeStr})`);
        }
        else
        {
            const data = await response.json();
            addSystemMessage('Error: ' + data.error);
        }

    } catch (error)
    {
        console.error('Error exporting history:', error);
        addSystemMessage('Error: Could not export history');
    }
} function showHelp()
{
    const helpText = `
Available Commands:<br>
• <strong>/help</strong> - Show this help message<br>
• <strong>/clear</strong> - Clear conversation history<br>
• <strong>/change &lt;type&gt;</strong> - Change AI personality (general, dumb, smart)<br>
• <strong>/export [filename]</strong> - Download chat history<br>
• <strong>/new</strong> - Start a new chat session<br><br>

<strong>Personality Types:</strong><br>
• <strong>general</strong> - AI-chan (friendly general assistant)<br>
• <strong>dumb</strong> - Dumb-chan (playful and silly)<br>
• <strong>smart</strong> - Smart-chan (intelligent and knowledgeable)<br><br>

<strong>Export Examples:</strong><br>
• <strong>/export</strong> - Download with auto-generated filename (JSON)<br>
• <strong>/export my_chat</strong> - Download as 'my_chat.json'<br>
• <strong>/export chat.txt</strong> - Download as text format<br><br>

You can also use the buttons and dropdown menu above for easy access to these features!
    `;
    addSystemMessage(helpText);
}

function newSession()
{
    if (confirm('Start a new chat session? Current conversation will be preserved but you\'ll get a new session ID.'))
    {
        createNewSession();
        document.getElementById('chatMessages').innerHTML = `
            <div class="message system">
                <div class="message-content">
                    New chat session started! 🎉<br>
                    Choose a personality above and start chatting.
                </div>
            </div>
        `;
    }
}

document.getElementById('messageInput').addEventListener('keypress', function (e)
{
    if (e.key === 'Enter' && !e.shiftKey)
    {
        e.preventDefault();
        sendMessage(e);
    }
});

document.getElementById('messageInput').focus();