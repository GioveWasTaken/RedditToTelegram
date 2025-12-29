# RTT - Reddit To Telegram

Automatically post cute cat and dog pictures from Reddit to your Telegram channel. Simple, automated, and with a web interface to control everything.

## What is this?

This bot grabs images and videos from Reddit (from subreddits like r/cats, r/doggos, etc.) and posts them to your Telegram channel automatically. You can configure which subreddits to monitor, how often to post, and control everything from a clean web dashboard.

## Important: Reddit API Credentials

**You NEED Reddit API credentials for this bot to work reliably.**

While technically the bot can scrape Reddit's public `.json` endpoints without authentication, Reddit will rate-limit you very quickly and the bot will stop working after just a few requests. Getting API credentials is free and takes 5 minutes - it's absolutely worth it.

### How to get Reddit API credentials (step by step)

1. Go to https://www.reddit.com/prefs/apps while logged into Reddit
2. Scroll to the bottom and click "create another app" (or "are you a developer? create an app")
3. Fill in the form:
   - **name**: anything you want (e.g., "MyTelegramBot")
   - **type**: select "script"
   - **description**: optional, leave blank if you want
   - **about url**: optional, leave blank
   - **redirect uri**: put `http://localhost:8080` (required but not used)
4. Click "create app"
5. You'll see your new app. Look for:
   - **client ID**: the random string under "personal use script" (looks like: `NYFLzLuDfKPSmx1PzdsDwA`)
   - **secret**: the longer random string next to "secret" (looks like: `zaoMTXlI1Ngao4C0OgBFTmhgPRTGTQ`)
6. Copy both values - you'll need them in the `.env` file

That's it. Free, no credit card needed, takes 5 minutes.

## What you need before starting

1. A Telegram bot token (get it from @BotFather on Telegram)
2. A Telegram channel where the bot will post (you must be admin)
3. Reddit API credentials (see above - seriously, get them)
4. Docker installed (recommended) OR Python 3.11+

## Quick Start with Docker (Easiest Way)

This is the recommended method. If you have Docker installed, you're 3 commands away from running the bot.

### Step 1: Clone this repository

```bash
git clone https://github.com/GioveWasTaken/RedditToTelegram.git
cd RedditToTelegram
```

### Step 2: Create your .env file

Copy the example file:

```bash
cp .env.example .env
```

Now edit `.env` with any text editor (Notepad, nano, vim, whatever) and fill in:

```env
# Get this from @BotFather on Telegram
TELEGRAM_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Your channel ID (starts with @ or is a negative number like -1001234567890)
TELEGRAM_CHAT_ID=@your_channel_name

# Get these from https://www.reddit.com/prefs/apps (see instructions above)
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_SECRET=your_reddit_secret_here

# Optional: change the web dashboard port (default is 1131)
WEB_PORT=1131
```

**Important notes:**
- For `TELEGRAM_CHAT_ID`: if your channel is `@mycoolchannel`, use that. If it's a private channel, you need the numeric ID (like `-1001234567890`)
- Don't leave spaces around the `=` sign
- Don't use quotes around values
- Make sure you actually filled in the Reddit credentials

### Step 3: Start the bot

```bash
docker-compose up -d
```

That's it. The bot is now running.

### Step 4: Open the web dashboard

Open your browser and go to:

```
http://localhost:1131
```

You'll see the dashboard where you can:
- Manually trigger posts
- Add/remove subreddits
- Change posting intervals
- See statistics

The bot starts automatically and will post at random intervals (default: every 15-60 minutes).

## Manual Installation (Without Docker)

If you prefer to run the bot directly with Python:

### Step 1: Clone and enter directory

```bash
git clone https://github.com/GioveWasTaken/RedditToTelegram.git
cd RedditToTelegram
```

### Step 2: Create a virtual environment

**On Linux/Mac:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**On Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials (same as Docker instructions above).

### Step 5: Run the bot

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 1131
```

The web dashboard will be available at `http://localhost:1131`

To run in the background, use `nohup` or `screen` on Linux, or run as a service.

## Configuration Explained

### Environment Variables (.env file)

These are loaded once when the bot starts:

| Variable | Required | Description |
|----------|----------|-------------|
| `TELEGRAM_TOKEN` | YES | Your bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | YES | Channel/chat ID where to post |
| `REDDIT_CLIENT_ID` | STRONGLY RECOMMENDED | Your Reddit app client ID |
| `REDDIT_SECRET` | STRONGLY RECOMMENDED | Your Reddit app secret |
| `WEB_PORT` | NO | Port for web dashboard (default: 1131) |

### Runtime Configuration (data/config.yaml)

These can be changed from the web dashboard or by editing `data/config.yaml`:

**Subreddits**: List of subreddits to pull content from
- Default includes: cats, catpictures, CatsInSinks, Floof, TuckedInKitties, doggos, rarepuppers, blackcats, etc.
- Add more from the web dashboard or edit the file directly

**Intervals** (in seconds):
- `min_seconds`: Minimum wait time between posts (default: 900 = 15 minutes)
- `max_seconds`: Maximum wait time between posts (default: 3600 = 60 minutes)
- The bot picks a random time between these two values for each post

**Tracking**:
- `reuse_days`: How many days before the same post can be reposted (default: 7 days)
- `cleanup_days`: How many days to keep post history (default: 30 days)

## How it Works

1. The bot starts a scheduler that runs at random intervals (between your min/max settings)
2. When it's time to post:
   - Picks a random subreddit from your list
   - Fetches the top posts from the last 24 hours
   - Filters out posts you've already sent recently
   - Picks a random post that has an image or video
   - Validates the media URL
   - Posts it to your Telegram channel
   - Records the post to avoid duplicates
3. Repeat

The bot supports:
- Images: JPG, PNG
- Animated images: GIF
- Videos: MP4, WebM, v.redd.it videos
- Imgur special formats: GIFV (auto-converted to MP4)

## Using the Web Dashboard

Access at `http://localhost:1131` (or whatever port you configured).

**Bot Controls**:
- Start/Stop: Control the automatic scheduler
- Send Now: Manually trigger a post immediately (ignores the schedule)

**Statistics**:
- Total posts sent (lifetime counter)
- URLs tracked (how many posts are remembered)
- Number of subreddits being monitored

**Subreddit Management**:
- Add new subreddits: just type the name (with or without `r/`)
- Remove subreddits: click the X next to any subreddit

**Configuration**:
- Change posting intervals
- Adjust reuse period (how long before reposting)
- Set cleanup period (how long to keep history)
- Save to apply changes (bot updates automatically)

## Data Files

All data is stored in the `data/` directory:

- `config.yaml` - Your runtime configuration (subreddits, intervals, etc.)
- `sent_posts.json` - Record of all posted URLs with timestamps
- `tracker.json` - Simple counter for total posts sent

These files are created automatically on first run. They persist between restarts, so your bot remembers what it has posted.

## Common Issues & Solutions

### Bot posts too frequently or too slowly

Change the min/max interval settings in the web dashboard. Values are in seconds:
- 900 seconds = 15 minutes
- 1800 seconds = 30 minutes
- 3600 seconds = 1 hour

### Getting "429 Too Many Requests" from Reddit

You're hitting Reddit's rate limit. This means:
1. You probably didn't set up Reddit API credentials
2. OR you have invalid credentials in your `.env` file

Double-check your `REDDIT_CLIENT_ID` and `REDDIT_SECRET` are correct.

### Bot posts duplicate content

Increase the `reuse_days` value in the configuration. For example, setting it to 14 means the bot won't repost the same content for 2 weeks.

### Telegram says "Bad Request: chat not found"

Your `TELEGRAM_CHAT_ID` is wrong. Make sure:
- If it's a public channel: use `@channelname` (with the @)
- If it's a private channel: use the numeric ID (like `-1001234567890`)
- Your bot must be added to the channel as an admin

### Web interface won't load

1. Make sure the bot is actually running: `docker-compose ps` or check the process
2. Check if another service is using port 1131: change `WEB_PORT` in `.env`
3. If using Docker, make sure the port is mapped correctly in `docker-compose.yml`

### "No new content found" message keeps appearing

This means all recent posts from your subreddits have already been sent. Either:
1. Add more subreddits to increase variety
2. Decrease the posting frequency (increase the intervals)
3. Lower the `reuse_days` value to allow reposting sooner

## Stopping the Bot

**With Docker:**
```bash
docker-compose down
```

**Manual/Python:**
Press `Ctrl+C` in the terminal where it's running

## Updating the Bot

**With Docker:**
```bash
git pull
docker-compose down
docker-compose build
docker-compose up -d
```

**Manual/Python:**
```bash
git pull
# Activate your venv if not already active
pip install -r requirements.txt --upgrade
# Restart the bot
```

## Advanced: Running as a System Service (Linux)

If you want the bot to start automatically on boot, create a systemd service:

1. Create `/etc/systemd/system/rtt-bot.service`:

```ini
[Unit]
Description=RTT - Reddit To Telegram Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/RedditToTelegram
ExecStart=/path/to/RedditToTelegram/.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 1131
Restart=always

[Install]
WantedBy=multi-user.target
```

2. Enable and start:

```bash
sudo systemctl enable rtt-bot
sudo systemctl start rtt-bot
sudo systemctl status rtt-bot
```

## FAQ

**Q: Do I need to keep my computer on?**
A: Yes, or run it on a server/VPS. For 24/7 operation, use a cloud server (DigitalOcean, AWS, Hetzner, etc.)

**Q: Can I run multiple instances for different channels?**
A: Yes, just copy the folder, change the `.env` file, and use a different port for each instance.

**Q: Does it post with captions?**
A: No, posts are sent without text. The media speaks for itself.

**Q: Can it post to multiple channels?**
A: Not currently. You'd need to run separate instances with different `.env` files.

**Q: Why "RTT"?**
A: Reddit To Telegram. Simple and clear.

**Q: Is this against Reddit's or Telegram's ToS?**
A: As long as you use the official API with proper credentials and don't abuse rate limits, you're fine. Don't spam, don't post copyrighted content inappropriately, be reasonable.

## License

MIT License - do whatever you want with this code.

## Credits

Built with:
- Python 3.11+
- FastAPI (web framework)
- python-telegram-bot (Telegram API)
- httpx (HTTP client)
- PyYAML (configuration)

Made for people who love cats and dogs and want to share that love automatically. This project was named GattoBot with the only propouse to share cat photos. :3
