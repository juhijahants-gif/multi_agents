# ResearchPilot AI — Setup

## File structure

```
Multi-Agent-Research-Generator/
├── app.py                   ← main Streamlit app (now gated by login)
├── login_ui.py               ← ⭐ NEW: styled login/signup screen (gold/green theme)
├── auth.py                   ← ⭐ NEW: Firebase Auth REST calls (sign in/up, reset)
├── firebase_config.py        ← Firestore (Admin SDK) — already wired, unchanged
├── agents/
│   ├── researcher.py          (OpenAI)
│   ├── critic.py               (Groq)
│   └── writer.py               (OpenAI)
├── graph/
│   ├── workflow.py
│   └── supervisior.py
├── utils/
│   ├── helper.py              ← reads keys from .env via get_env()
│   └── prompts.py
├── pdf/
│   └── report_generator.py
├── styles/
│   └── style.css
├── requirements.txt          ← filled in (was empty)
├── .env.example               ← ⭐ NEW: every key the app needs, template only
├── .gitignore
└── serviceAccountKey.json    ← ⚠️ YOU ADD THIS (Firebase Admin key, gitignored)
```

## Is Firebase connected?

Yes — `firebase_config.py` already uses the **Admin SDK** correctly (Firestore,
via a service account file), which is the right pattern for a Python/Streamlit
backend. It was just missing the file itself. You only need to add one file:

`serviceAccountKey.json` → Firebase Console → Project Settings → Service Accounts →
"Generate new private key" → save it in the project root.

The **login screen** (new) uses a *different* Firebase key — the Web API key —
because logging a user in/out is a client-auth action (Identity Toolkit REST API),
not a Firestore action. That one goes in `.env` as `FIREBASE_API_KEY`.

## How to connect your keys (one file)

```bash
cp .env.example .env
```
Then paste your **rotated** keys into `.env`:
- `OPENAI_API_KEY`, `GROQ_API_KEY` — used by the agents right now
- `LANGSMITH_API_KEY` — tracing, shown in the sidebar status
- `NVIDIA_API_KEY` — not called anywhere yet, ready for when you add it
- `IMGBB_API_KEY` — for a shareable report-image link, not wired into `pdf/report_generator.py` yet
- `FIREBASE_API_KEY` — the Web API key, powers the new login screen

⚠️ Rotate the Groq/OpenAI/NVIDIA/LangSmith keys you shared earlier before
pasting anything — they were posted in a chat screenshot and should be
treated as already compromised.

## Run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

You'll land on the login screen first. Sign up with any email/password
(6+ chars) to create a Firebase Auth account, then you're dropped into the
existing research app. The sidebar now also shows a live connected/not-connected
badge per key instead of always saying "Connected."

## What's not wired (by design, needs your input)

- **Social login buttons** (Google/Facebook/Instagram/X) are shown for visual
  parity with your design, but not functional — real OAuth in Streamlit needs
  a redirect flow + provider app credentials (a Google Cloud OAuth client ID,
  a Facebook App ID, etc.). Happy to wire one up once you have those.
- **ImgBB** isn't called by `report_generator.py` yet — say the word and I'll
  add the upload-and-get-link step to the PDF export flow.
