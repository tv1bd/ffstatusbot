# PARAHEX Status Console

Standalone web application for checking Free Fire player status in real-time.

## Features

- 🤖 Auto-connecting bot system
- 🔍 Real-time player status lookup
- 🎮 Game mode and squad information
- 📊 Playing time tracking
- 🔐 Secure credential management

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure bot credentials:**
   - Copy `config.example.json` to `config.json`
   - Edit `config.json` and add your bot credentials:
```json
{
  "bot_uid": "YOUR_BOT_UID",
  "bot_password": "YOUR_BOT_PASSWORD"
}
```

3. **Run the application:**
```bash
python app.py
```

4. **Open in browser:**
```text
http://127.0.0.1:5000
```

## Usage

1. The bot will automatically connect when you first check a player status
2. Enter any player UID in the search box
3. Click "Check Status" to see their current game status
4. Use "Reconnect Bot" button if connection is lost

## Security Notes

- ⚠️ **NEVER commit `config.json` to version control**
- The `.gitignore` file is configured to exclude `config.json`
- Bot credentials are stored locally and never exposed to website users
- Use only accounts you own or are authorized to use

## API Endpoints

```text
GET  /                    - Main web interface
GET  /api/bot_status      - Get bot connection status
GET  /api/status/<uid>    - Check player status (auto-connects bot)
POST /api/reconnect       - Manually reconnect bot
```

## Project Structure

```
StatusCheckerStandalone/
├── app.py                    # Flask application
├── config.json              # Bot credentials (DO NOT COMMIT)
├── config.example.json      # Configuration template
├── templates/
│   └── index.html          # Web interface
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Troubleshooting

**Bot won't connect:**
- Check your credentials in `config.json`
- Ensure the bot account is valid
- Try clicking "Reconnect Bot"

**Player status not showing:**
- Verify the player UID is correct
- Check bot connection status
- Look at the session log for errors

## 🙏 Credits & Project Inspiration

**Delta Bhai YT** - Complete concept, guidance, and inspiration

**Developed by:** RedZed (PARAHEX Team)

## License

Use responsibly and only with accounts you own or are authorized to use.
