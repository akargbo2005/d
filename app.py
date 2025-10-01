from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit

app = Flask(__name__)
socketio = SocketIO(app)

# HTML template (shared for both staff + display, mode differs by URL)
TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>DMV Ticket Display</title>
  <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@500&display=swap" rel="stylesheet">
  <style>
    body {
      font-family: 'Roboto', sans-serif;
      background: #111;
      color: #fff;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 100vh;
      margin: 0;
    }
    h1 {
      margin-bottom: 40px;
      font-size: 48px;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: #00d4ff;
    }
    .sections {
      display: flex;
      gap: 40px;
      margin-bottom: 50px;
    }
    .section {
      width: 220px;
      height: 220px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      font-weight: bold;
      border-radius: 20px;
      background-color: #444;
      transition: background-color 0.5s, transform 0.3s;
      box-shadow: 0 8px 16px rgba(0,0,0,0.5);
    }
    .section.active {
      background-color: #28a745;
      transform: scale(1.05);
    }
    .controls {
      display: flex;
      gap: 20px;
    }
    button {
      padding: 15px 30px;
      font-size: 18px;
      border: none;
      border-radius: 10px;
      background-color: #00d4ff;
      color: black;
      font-weight: bold;
      cursor: pointer;
      transition: background-color 0.3s, transform 0.2s;
    }
    button:hover {
      background-color: #00a6cc;
      transform: scale(1.05);
    }
  </style>
</head>
<body>
  <h1>Now Serving</h1>
  <div class="sections">
    <div id="section1" class="section">Section 1</div>
    <div id="section2" class="section">Section 2</div>
    <div id="section3" class="section">Section 3</div>
  </div>

  {% if control %}
  <div class="controls">
    <button onclick="callSection('section1')">Call Section 1</button>
    <button onclick="callSection('section2')">Call Section 2</button>
    <button onclick="callSection('section3')">Call Section 3</button>
  </div>
  {% endif %}

  <script src="https://cdn.socket.io/4.6.1/socket.io.min.js"></script>
  <script>
    const socket = io();

    // When server tells us which section is active
    socket.on('update_section', sectionId => {
      document.querySelectorAll('.section').forEach(el => el.classList.remove('active'));
      document.getElementById(sectionId).classList.add('active');
    });

    // Send "call" from control screen
    function callSection(sectionId) {
      socket.emit('call_section', sectionId);
    }
  </script>
</body>
</html>
"""

@app.route("/")
def display():
    return render_template_string(TEMPLATE, control=False)

@app.route("/control")
def control():
    return render_template_string(TEMPLATE, control=True)

@socketio.on("call_section")
def handle_call(sectionId):
    # Broadcast update to ALL connected screens
    emit("update_section", sectionId, broadcast=True)

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
