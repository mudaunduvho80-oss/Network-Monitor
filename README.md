# Mudau Network Control (NetControl)

NetControl has two parts:

- **Render dashboard:** hosts the web interface and receives monitoring data.
- **Local monitoring agent:** runs on the Windows laptop connected to your home router. It scans that private network and securely sends results to the Render dashboard.

The Render server cannot scan your home Wi-Fi directly. The local agent is required for device discovery, router checks, connectivity, packet-loss/jitter measurements and speed tests.

## 1. Configure Render

In your Render web service:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn run:app`
- Add an environment variable named `NETCONTROL_AGENT_TOKEN`.

Generate a strong token in PowerShell:
```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```
Copy the generated value into Render's `NETCONTROL_AGENT_TOKEN`. Keep it private. Do not commit it to GitHub or share it.

Redeploy after adding the environment variable.

## 2. Run the local agent on Windows

Download/clone this same project onto the Windows laptop connected to your home Wi-Fi. Open its folder in VS Code.

Create and activate a virtual environment, then install requirements:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set the Render URL and the **same token** used in Render (replace the examples):
```powershell
$env:NETCONTROL_URL="https://YOUR-RENDER-SERVICE.onrender.com"
$env:NETCONTROL_AGENT_TOKEN="PASTE_THE_SAME_RANDOM_TOKEN_HERE"
python local_agent.py
```

Keep this terminal window open. The agent sends monitoring snapshots about every 30 seconds. Speed tests run at startup and then every 15 minutes by default. You can stop the agent with Ctrl+C.

## 3. What the measurements mean

- **Connected devices:** devices that respond to an ICMP ping on the laptop's local IPv4 subnet. Sleeping phones, firewalls and Wi-Fi client isolation can hide devices. This is not guaranteed to be the router's complete client list.
- **Router:** checks common management ports from the laptop. It does not log in or change router settings.
- **Download/upload:** internet speed-test results measured from the laptop, not per-device traffic usage.
- **Packet loss:** percentage of 10 ping probes that did not receive a reply.
- **Jitter:** average absolute difference between consecutive successful ping times. If too few replies arrive, jitter is unavailable.
- **Reports:** CSV snapshots collected in the current Render process. Render may restart/redeploy and clear this in-memory history.

The agent must be running, the laptop must be on and connected to the home network, and it must have internet access. The latest agent data is treated as offline after 90 seconds without an update.

## Security

- Keep `NETCONTROL_AGENT_TOKEN` secret and use the same value in Render and the local agent.
- Never commit `.env`, router passwords, or tokens.
- The dashboard's monitoring APIs display information sent by your agent. If your Render service is publicly accessible, anyone who can reach its dashboard/API may be able to view that monitoring data. Use Render access controls or add dashboard authentication before monitoring a sensitive network.
- Only monitor networks you own or are authorised to administer.

## Local-only development (without Render)

The project can still be run locally:
```powershell
python run.py
```
Open http://127.0.0.1:5000. To use the local-agent-to-cloud workflow, configure the environment variables and point `NETCONTROL_URL` to your deployed Render URL.


## Public visitor browser monitoring

The dashboard now runs connection checks in each visitor's browser. Download/upload figures measure transfer throughput between that browser and this Render service; they are not a certified ISP speed test and vary with Render region/load. Latency, jitter and failed-request percentage are approximate browser HTTP measurements to this service, not ICMP measurements to arbitrary internet hosts. Reports are stored in that visitor's browser localStorage and are not shared with other visitors. Browsers cannot enumerate private Wi-Fi devices, read router credentials, or reliably expose local IP/DNS details; those features still require a local agent or router integration.
