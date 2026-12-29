import os
import re
import asyncio
import threading
import concurrent.futures

import discord
from discord.ext import commands
from flask import Flask, render_template_string, request, jsonify

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Discord Voice Bot</title>
<style>
body{font-family:'Segoe UI',Arial,sans-serif;background:#2c2f33;color:#fff;display:flex;justify-content:center;align-items:center;min-height:100vh;margin:0}
.box{background:#40444b;padding:28px;border-radius:10px;width:400px;max-width:90%;text-align:center;box-shadow:0 4px 15px rgba(0,0,0,.5)}
h1{color:#7289da;margin:0 0 18px;font-size:22px}
input{width:92%;padding:10px;margin:8px 0;border:none;border-radius:5px;background:#2c2f33;color:#fff;font-size:14px}
button{width:100%;padding:10px;margin-top:10px;border:none;border-radius:5px;background:#7289da;color:#fff;font-size:16px;cursor:pointer}
button:hover{background:#5b6eae}
button.gray{background:#4f545c}
button.gray:hover{background:#5d6269}
#status{margin-top:14px;font-size:14px;color:#aaa;word-break:break-word}
.err{color:#f04747}
.ok{color:#43a047}
</style>
</head>
<body>
<div class="box">
<h1>Discord Voice Bot</h1>
<input id="token" type="password" placeholder="Your Discord user token">
<input id="link" placeholder="Invite link e.g. https://discord.gg/xxxxx">
<button onclick="go()">Connect &amp; Join</button>
<button class="gray" onclick="disc()">Disconnect</button>
<p id="status"></p>
</div>
<script>
function setStatus(msg, cls){
  var s = document.getElementById('status');
  s.textContent = msg;
  s.className = cls || '';
}
async function go(){
  var t = document.getElementById('token').value.trim();
  var l = document.getElementById('link').value.trim();
  if(!t || !l){ setStatus('Please fill in both fields.', 'err'); return; }
  setStatus('Connecting to Discord... this can take up to 30s.', '');
  try{
    var r = await fetch('/connect', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({token:t, link:l})
    });
    var d = await r.json();
    if(d.status === 'success'){ setStatus(d.message, 'ok'); }
    else{ setStatus('Error: ' + d.message, 'err'); }
  }catch(e){
    setStatus('Connection failed: ' + e.message, 'err');
  }
}
async function disc(){
  setStatus('Disconnecting...', '');
  try{
    var r = await fetch('/disconnect', {method:'POST'});
    var d = await r.json();
    setStatus(d.message, d.status === 'success' ? 'ok' : 'err');
  }catch(e){
    setStatus('Request failed.', 'err');
  }
}
</script>
</body>
</html>
"""

app = Flask(__name__)


class BotController:
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        self.client = None
        self.vc = None
        self.gw_task = None

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def submit(self, coro, timeout=45):
        fut = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return fut.result(timeout=timeout)

    async def stop_existing(self):
        if self.vc is not None:
            try:
                await self.vc.disconnect(force=True)
            except Exception:
                pass
            self.vc = None

        if self.client is not None:
            try:
                await self.client.close()
            except Exception:
                pass
            self.client = None

        if self.gw_task is not None and not self.gw_task.done():
            self.gw_task.cancel()
            try:
                await self.gw_task
            except Exception:
                pass
        self.gw_task = None
        await asyncio.sleep(0.5)

    async def connect_and_join(self, token, invite_url):
        await self.stop_existing()

        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.voice_states = True

        client = commands.Bot(command_prefix=".", intents=intents, self_bot=True)
        self.client = client

        # Try user-token auth first, then bot-token auth as a fallback.
        last_exc = None
        logged_in = False
        for bot_flag in (False, True):
            try:
                await client.login(token, bot=bot_flag)
                logged_in = True
                break
            except discord.LoginFailure as e:
                last_exc = e
                await asyncio.sleep(0.4)
            except Exception as e:
                raise RuntimeError(f"Login failed: {e}")

        if not logged_in:
            raise RuntimeError(
                "Invalid token. Make sure you copied the 'authorization' request "
                "header from Discord in your browser, not a bot token."
            )

        # The gateway must actually connect after login.
        self.gw_task = asyncio.create_task(client.connect())
        try:
            await asyncio.wait_for(client.wait_for("ready"), timeout=25)
        except asyncio.TimeoutError:
            if self.gw_task.done() and self.gw_task.exception():
                raise RuntimeError(f"Gateway error: {self.gw_task.exception()}")
            raise RuntimeError("Gateway did not become ready in time")

        # Resolve the invite.
        try:
            invite = await client.fetch_invite(invite_url, with_counts=True)
        except Exception as e:
            raise RuntimeError(f"Could not fetch invite: {e}")

        guild = invite.guild
        if guild is None:
            raise RuntimeError("That invite is not for a server voice channel")

        # Join the guild if the account is not a member yet.
        if client.get_guild(guild.id) is None:
            try:
                await client.accept_invite(invite_url)
            except discord.HTTPException as e:
                raise RuntimeError(f"Could not accept invite: {e}")
            await asyncio.sleep(2)

        channel = invite.channel
        if channel is None:
            raise RuntimeError("Invite does not resolve to a channel")
        if not isinstance(channel, (discord.VoiceChannel, discord.StageChannel)):
            raise RuntimeError("Invite must point to a voice channel, not a text channel")

        # Voice connect, with status reporting if Discord rejects it.
        vc = None
        last_voice_err = None
        for attempt in range(3):
            try:
                vc = await channel.connect(timeout=20, reconnect=True)
                break
            except Exception as e:
                last_voice_err = e
                await asyncio.sleep(2)

        if vc is None:
            raise RuntimeError(
                f"Voice connect failed after 3 attempts: {last_voice_err}"
            )

        self.vc = vc

        try:
            await client.change_presence(activity=discord.Game(name="Online via Web"))
        except Exception:
            pass

        return f"Connected as {client.user.name} to voice channel '{channel.name}'"


controller = BotController()


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/ping")
def ping():
    return jsonify({"ok": True})


@app.route("/connect", methods=["POST"])
def connect_endpoint():
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    link = (data.get("link") or "").strip()

    if not token:
        return jsonify({"status": "error", "message": "No token provided"})
    if not link:
        return jsonify({"status": "error", "message": "No invite link provided"})

    m = re.search(r"discord(?:app)?\.(?:gg|com)/invite/([A-Za-z0-9-]+)", link)
    if not m:
        return jsonify({"status": "error", "message": "Invalid invite link format"})
    invite_url = f"https://discord.gg/{m.group(1)}"

    try:
        message = controller.submit(
            controller.connect_and_join(token, invite_url), timeout=60
        )
        return jsonify({"status": "success", "message": message})
    except concurrent.futures.TimeoutError:
        return jsonify({"status": "error", "message": "Timed out connecting to Discord"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route("/disconnect", methods=["POST"])
def disconnect_endpoint():
    try:
        controller.submit(controller.stop_existing(), timeout=25)
        return jsonify({"status": "success", "message": "Disconnected."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)), threaded=True)