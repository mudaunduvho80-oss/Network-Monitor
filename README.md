# Mudau Network Control (NetControl)

Local Flask network dashboard for the network this computer is connected to.

## Run on Windows
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```
Open http://127.0.0.1:5000

If activation is blocked:
```powershell
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe run.py
```

## Router access
The Router Management page detects the default gateway, checks common local management ports, and provides a link to a detected HTTP/HTTPS router sign-in page. This works across manufacturers when their router exposes one of those interfaces. Sign in with credentials authorised by the owner.

This is not a universal router configuration API. Changing Wi-Fi settings, blocking clients, rebooting, or retrieving the authoritative client list requires a supported interface for the exact router model and firmware (such as a vendor API or SNMP). NetControl does not bypass authentication or change settings automatically.

## Device names
NetControl tries reverse DNS and Windows NetBIOS lookup. Names such as "Galaxy A15" are shown only if the device/router publishes a discoverable name. Many Android/iOS phones do not, so they may appear as "Unknown device". A router's client-list API is usually needed for reliable friendly names.

## Discovery limits and safety
The local scan uses ping on the private IPv4 subnet, limited to /24 or smaller. Devices that sleep, block ping, or are isolated by the Wi-Fi access point may not appear. This is not a guaranteed complete Wi-Fi client list.

Use only on networks you own or are authorised to administer. Keep Flask bound to 127.0.0.1 and never commit router passwords or API keys to GitHub.

## API endpoints
- GET /api/status
- GET /api/network-info
- GET /api/connectivity
- GET /api/devices
- GET /api/router
\n\n## Alerts monitoring\nThe Alerts page polls the local Flask server every 5 seconds while the page is open. The server pings 1.1.1.1 and records online/offline transitions and recovery. Keep `python run.py` running and leave Alerts open during testing. Events are held in memory and reset when the server restarts. This monitors internet reachability, not every router-side event.\n