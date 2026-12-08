NORIX TCP BOT — Login + Status API

The root bot keeps the existing multi-account login/session flow. The only
in-game command is:

  /status <uid>

The command queries the active bot's online connection and sends the JSON result
back in-game. Other in-game commands are ignored.

Run the bot and API together from the project root:

  pip install -r requirements.txt
  python main.py

The local JSON API is available at:

  GET http://127.0.0.1:5000/api/status/<uid>

Example:

  http://127.0.0.1:5000/api/status/2026869882

The health endpoint reports whether an online bot connection is ready:

  GET http://127.0.0.1:5000/health

The API listens on 127.0.0.1 by default. To change the bind address or port,
set STATUS_API_HOST and STATUS_API_PORT in the root .env file. Keep the host
local unless the API is protected before exposing it to a network.
