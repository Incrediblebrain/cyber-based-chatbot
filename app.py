from flask import Flask, request, jsonify, render_template_string
import datetime # Added for time/date functionality
import random   # Added for randomizing responses

app = Flask(__name__)

# ===========================
# CONFIGURATION
# ===========================
USER_NAME = "SHREYAS" 
# ===========================

# HTML/CSS/JS Template 
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Terminal: SHREYAS</title>
    <link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap" rel="stylesheet">
    <style>
        :root {
            --neon-cyan: #0ff;
            --neon-pink: #f0f;
            --dark-bg: #050510;
            --terminal-green: #39ff14;
            --alert-red: #ff2a2a;
        }
        body {
            margin: 0;
            font-family: 'Share Tech Mono', monospace;
            background-color: var(--dark-bg);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            overflow: hidden;
            color: var(--neon-cyan);
        }
        .grid-bg {
            position: absolute;
            top: 0; left: 0; width: 100%; height: 100%;
            background: 
                linear-gradient(transparent 60%, rgba(16, 16, 35, 1) 100%),
                repeating-linear-gradient(0deg, transparent 0%, transparent 2px, var(--neon-pink) 2px, var(--neon-pink) 4px),
                repeating-linear-gradient(90deg, transparent 0%, transparent 2px, var(--neon-cyan) 2px, var(--neon-cyan) 4px);
            background-size: 100% 100%, 100px 100px, 100px 100px;
            transform: perspective(500px) rotateX(60deg) translateY(-100px);
            animation: gridMove 5s infinite linear;
            opacity: 0.25;
            z-index: -1;
        }
        @keyframes gridMove {
            0% { background-position: 0 0, 0 0, 0 0; }
            100% { background-position: 0 100px, 0 100px, 0 100px; }
        }
        .crt-overlay {
            position: fixed;
            top: 0; left: 0; width: 100vw; height: 100vh;
            background: repeating-linear-gradient(
                0deg,
                rgba(0, 0, 0, 0.15),
                rgba(0, 0, 0, 0.15) 1px,
                transparent 1px,
                transparent 3px
            );
            pointer-events: none;
            z-index: 10;
        }
        .terminal-container {
            width: 90%;
            max-width: 800px;
            height: 85vh;
            border: 2px solid var(--neon-cyan);
            box-shadow: 0 0 25px var(--neon-cyan), inset 0 0 10px var(--neon-cyan);
            background: rgba(5, 5, 16, 0.92);
            display: flex;
            flex-direction: column;
            position: relative;
            backdrop-filter: blur(8px);
            border-radius: 5px;
        }
        .terminal-container::before {
            content: ''; position: absolute; top: -5px; left: -5px; width: 20px; height: 20px;
            border-top: 4px solid var(--neon-pink); border-left: 4px solid var(--neon-pink);
        }
        .terminal-container::after {
            content: ''; position: absolute; bottom: -5px; right: -5px; width: 20px; height: 20px;
            border-bottom: 4px solid var(--neon-pink); border-right: 4px solid var(--neon-pink);
        }
        .terminal-header {
            padding: 20px;
            border-bottom: 2px solid var(--neon-pink);
            text-align: center;
            font-size: 1.4rem;
            text-transform: uppercase;
            letter-spacing: 3px;
            text-shadow: 0 0 15px var(--neon-pink);
            background: rgba(255, 0, 255, 0.05);
            animation: flicker 4s infinite;
        }
        @keyframes flicker {
            0%, 100% { opacity: 1; text-shadow: 0 0 15px var(--neon-pink); }
            50% { opacity: 0.85; text-shadow: 0 0 5px var(--neon-pink); }
        }
        .chat-log {
            flex: 1;
            overflow-y: auto;
            padding: 25px;
            display: flex;
            flex-direction: column;
            gap: 18px;
            scrollbar-width: thin;
            scrollbar-color: var(--neon-cyan) var(--dark-bg);
        }
        .chat-log::-webkit-scrollbar { width: 8px; }
        .chat-log::-webkit-scrollbar-thumb { background: var(--neon-cyan); }
        .message {
            max-width: 80%;
            padding: 12px 18px;
            font-size: 1.1rem;
            line-height: 1.5;
            position: relative;
            animation: slideIn 0.3s ease-out forwards;
            opacity: 0;
        }
        @keyframes slideIn {
            from { transform: translateY(15px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        .bot-msg {
            align-self: flex-start;
            border-left: 4px solid var(--terminal-green);
            background: linear-gradient(90deg, rgba(57, 255, 20, 0.1) 0%, transparent 100%);
            color: var(--terminal-green);
            text-shadow: 0 0 8px rgba(57, 255, 20, 0.6);
        }
        .bot-msg::before { 
            content: "[SYSTEM]: "; 
            font-weight: bold; font-size: 0.8em; opacity: 0.8; display: block; margin-bottom: 5px;
        }
        .user-msg {
            align-self: flex-end;
            border-right: 4px solid var(--neon-pink);
            background: linear-gradient(-90deg, rgba(255, 0, 255, 0.15) 0%, transparent 100%);
            color: var(--neon-pink);
            text-shadow: 0 0 8px rgba(255, 0, 255, 0.6);
            text-align: right;
        }
        .user-msg::before { 
            content: "[SHREYAS]: "; 
            font-weight: bold; font-size: 0.8em; opacity: 0.8; display: block; margin-bottom: 5px;
        }
        .input-area {
            display: flex;
            border-top: 2px solid var(--neon-cyan);
            padding: 15px;
            background: rgba(0,0,0,0.6);
        }
        input[type="text"] {
            flex: 1;
            background: transparent;
            border: none;
            border-bottom: 1px dashed var(--neon-cyan);
            color: var(--neon-cyan);
            font-family: 'Share Tech Mono', monospace;
            font-size: 1.2rem;
            padding: 10px;
            outline: none;
            transition: 0.3s;
        }
        input[type="text"]:focus {
            border-bottom: 1px solid white;
            box-shadow: 0 10px 20px -10px rgba(0,255,255,0.3);
        }
        button {
            margin-left: 15px;
            background: transparent;
            border: 1px solid var(--neon-cyan);
            color: var(--neon-cyan);
            padding: 0 30px;
            font-family: 'Share Tech Mono', monospace;
            font-size: 1.1rem;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.2s;
            text-transform: uppercase;
        }
        button:hover {
            background: var(--neon-cyan);
            color: var(--dark-bg);
            box-shadow: 0 0 15px var(--neon-cyan);
        }
        #typingIndicator {
            display: none; color: white; font-style: italic; margin-top: 5px; font-size: 0.9rem; animation: pulse 1s infinite;
        }
        @keyframes pulse { 0% { opacity: 0.3; } 50% { opacity: 1; } 100% { opacity: 0.3; } }
    </style>
</head>
<body>
    <div class="grid-bg"></div>
    <div class="crt-overlay"></div>
    <div class="terminal-container">
        <div class="terminal-header">
            // SYSTEM ONLINE // WELCOME, {{ user_name_jinja }} //
        </div>
        <div class="chat-log" id="chatLog">
            <div class="message bot-msg">Authentication verified.<br>User: {{ user_name_jinja }} detected.<br>Type <b>'help'</b> to see available commands.</div>
        </div>
        <div class="input-area">
            <div style="width: 100%;">
                <input type="text" id="userInput" placeholder="> Input command..." autocomplete="off">
                <div id="typingIndicator">Processing data stream...</div>
            </div>
            <button onclick="sendMessage()">SEND</button>
        </div>
    </div>
    <script>
        const chatLog = document.getElementById('chatLog');
        const userInput = document.getElementById('userInput');
        const typingIndicator = document.getElementById('typingIndicator');
        userInput.focus();
        userInput.addEventListener("keypress", function(event) {
            if (event.key === "Enter") { sendMessage(); }
        });
        function appendMessage(text, sender) {
            const msgDiv = document.createElement('div');
            msgDiv.classList.add('message');
            msgDiv.classList.add(sender === 'user' ? 'user-msg' : 'bot-msg');
            msgDiv.innerHTML = text; 
            chatLog.appendChild(msgDiv);
            chatLog.scrollTop = chatLog.scrollHeight;
        }
        async function sendMessage() {
            const text = userInput.value.trim();
            if (text === "") return;
            appendMessage(text, 'user');
            userInput.value = '';
            typingIndicator.style.display = "block";
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: `msg=${encodeURIComponent(text)}`
                });
                const data = await response.json();
                typingIndicator.style.display = "none";
                setTimeout(() => appendMessage(data.reply, 'bot'), 300);
            } catch (error) {
                console.error('Error:', error);
                typingIndicator.style.display = "none";
                appendMessage("CRITICAL ERROR: SERVER DISCONNECTED.", 'bot');
            }
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_TEMPLATE, user_name_jinja=USER_NAME)

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.form.get("msg", "").strip().lower()
    
    # Initialize response
    bot_reply = ""

    # --- EXTENDED BOT LOGIC ---

    # 1. Greetings
    if any(word in user_msg for word in ["hello", "hi", "hey", "start"]):
         bot_reply = f"Connection established. Greetings, {USER_NAME}. Ready for instructions."
    
    # 2. Identity
    elif "who are you" in user_msg:
         bot_reply = f"I am the Cyber-Interface Assistant v9.0, specifically configured for user: {USER_NAME}."
    
    # 3. Status Check
    elif "status" in user_msg or "how are you" in user_msg:
        statuses = [
            "All systems nominal. CPU at 12%. Ready.",
            "Thermal levels optimal. Data stream active.",
            "Operating at peak efficiency, Shreyas.",
            "Scanning for threats... None found. I am good."
        ]
        bot_reply = random.choice(statuses)

    # 4. Time and Date (Dynamic)
    elif "time" in user_msg:
        now = datetime.datetime.now().strftime("%H:%M:%S")
        bot_reply = f"Current System Chronometer: {now}"
    
    elif "date" in user_msg or "day" in user_msg:
        today = datetime.date.today().strftime("%A, %B %d, %Y")
        bot_reply = f"Calendar Log: {today}"

    # 5. Jokes
    elif "joke" in user_msg:
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "I would tell you a UDP joke, but you might not get it.",
            "Hardware: The part of the computer you can kick.",
            "There are 10 types of people in the world: Those who understand binary, and those who don't."
        ]
        bot_reply = f"{random.choice(jokes)} <br>[LAUGHTER_PROTOCOL_INITIATED]"

    # 6. Creator Info
    elif "created" in user_msg or "maker" in user_msg:
        bot_reply = f"I was architected by Python code, but I answer only to {USER_NAME}."

    # 7. Math (Simple)
    elif "calc" in user_msg or "+" in user_msg or "-" in user_msg or "*" in user_msg:
        bot_reply = "Math Processor Online. (Please implement `eval` carefully, currently disabled for security protocol)."

    # 8. Help / Commands
    elif "help" in user_msg or "command" in user_msg:
        bot_reply = """
        <b>AVAILABLE COMMANDS:</b><br>
        > TIME / DATE - Check temporal status<br>
        > STATUS - System diagnostics<br>
        > JOKE - Initiate humor module<br>
        > WHO ARE YOU - Identity verification<br>
        > EXIT - Terminate session
        """

    # 9. Closing
    elif "bye" in user_msg or "exit" in user_msg or "quit" in user_msg:
        bot_reply = f"Terminating session. Goodbye, {USER_NAME}. <br>...Connection Closed..."
    
    # 10. Default / Unknown
    else:
        bot_reply = f"Command '{user_msg}' not recognized in database. <br>Type <b>'help'</b> for valid protocols."

    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)