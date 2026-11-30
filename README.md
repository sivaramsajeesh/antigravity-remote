# Antigravity Remote

Use your phone to send prompts to Google Antigravity on your laptop, even when the phone is on mobile data or another Wi-Fi network. The phone connects through Google's built-in Remote Control. The Expo app in this repository includes a setup screen and opens Google's dashboard in your browser.

## Set up the laptop

1. Open the current **Google Antigravity App** and sign in.
2. Go to **Settings → Application** and turn on **Enable Remote Control**. Give the laptop a recognizable device name if you use multiple machines.
3. Leave Antigravity open and keep the laptop powered on, awake and connected to the internet. Check that closing the lid will not put it to sleep if you plan to leave it closed.

## Connect from your phone

1. Open [Google's Antigravity dashboard](https://antigravity.google.com/) in your phone's browser.
2. Sign in with the same Google account as on your laptop.
3. Tap the instance switcher and select your laptop. Open an existing conversation or start a new task.
4. Send a short prompt and check that it appears on the laptop. Before leaving, repeat the check with your phone on mobile data.

The desktop workflow requires no package installation, API key, or port forwarding. You can add Google's dashboard to your home screen for quick access.

## Troubleshooting

- **The laptop is missing.** Check that Remote Control is enabled, the laptop is awake and online, and both devices are signed into the same Google account.
- **The setting is missing.** Update the Antigravity App and check whether your account or organization allows Remote Control.
- **The laptop will be asleep or offline.** Google's [Remote Agents](https://antigravity.google/docs/remote-agents/) can run tasks on Google's infrastructure in a separate remote conversation.

See [Google's Remote Control guide](https://antigravity.google/docs/remote-control/) for desktop troubleshooting and CLI setup.

## Develop the Expo setup screen

Install Node.js and use a compatible version of Expo Go or an emulator for the Expo SDK declared in [mobile/package.json](mobile/package.json).

```sh
cd mobile
npm ci
npm start
```

Open the app, follow the two setup steps on the first screen and tap **Open Antigravity in browser**.

## Local SDK prototype

The original prototype in `backend/` creates a separate Python SDK agent with in-memory chat history and text replies. Its web dashboard is for local development on the laptop. If you previously used a LAN or tunnel setup for it, switch to the Google Remote Control setup above to access your laptop from another device.

From the repository root, with Python 3.10 or newer and an activated virtual environment:

```sh
python -m pip install -r backend/requirements.txt
python backend/main.py
```

Open `http://127.0.0.1:8765/` on the laptop. For optional credentials and system instructions, copy [backend/.env.example](backend/.env.example) to `backend/.env` and follow the [SDK authentication instructions](https://antigravity.google/docs/sdk/). For Android emulator development, you can forward port 8765 with `adb reverse tcp:8765 tcp:8765` and use `127.0.0.1` in the app's prototype settings.

## License

[MIT](LICENSE)
