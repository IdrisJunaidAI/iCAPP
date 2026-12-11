# Student quickstart

## Start in your browser

Open [iCAPP](https://icapp-uucb.onrender.com). No local installation, Copilot subscription, or model credentials are needed for guest discovery. The hosted service may take time to start if idle. Use Integrated Journey to select an applicant route, explore colleges and academic programs, compare evidence, and prepare a plan. Verify all decisions with the institution.

## Develop in GitHub Codespaces

This repository provides a proposed Python development container configuration. On the repository page choose Code, Codespaces, and Create codespace on the branch containing the configuration. Wait for environment setup to complete. Codespaces access, quotas and charges depend on your GitHub account; stop or delete unused codespaces.

In the terminal run:

```sh
.venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Use the Ports tab to open port 8000 in your browser. Keep the forwarded port private. The container defaults to guest-only mode and disables automatic national data downloads. The checked-in public evidence snapshots supply the local application. Do not add production credentials to a development codespace.

## Local development

Install Git and Python 3.12 (the validated CI version).

```sh
git clone https://github.com/IdrisJunaidAI/iCAPP.git
cd iCAPP
python -m venv .venv
```

Activate the environment: macOS/Linux: `source .venv/bin/activate`; Windows PowerShell: `.\.venv\Scripts\Activate.ps1`. Install dependencies and launch:

```sh
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 or http://127.0.0.1:8000/docs for API documentation. For a local guest-only run, set ICAPP_AUTH_PILOT=0 and ICAPP_DISABLE_AUTO_IMPORT=1 in your shell; leave optional advisor credentials unset. The server does not automatically load .env.example.

## Try the workflow

1. Select a transfer or first-year applicant in Integrated Journey.
2. Search a non-identifying academic interest and optional state or credential.
3. Review historical award evidence, compare institutions and inspect official sources.
4. Explore applicable nursing, transfer and funding resources.
5. Build an application checklist using confirmed dates, then export it if needed.

Never enter student records, application credentials or personal documents. This is academic decision support, not an admission, licensure or funding authority. See [validation](validation.md) and [limitations](../LIMITATIONS.md).

The Codespaces configuration must be smoke-tested in a newly created codespace before it is considered verified. The existing hosted application is already qualified.
