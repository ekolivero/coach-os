# Coach OS

Coach OS is a Hermes Agent + Open WebUI stack for vertical HR workflows: psychometric assessment support, onboarding documentation, candidate/employee document review, and auditable HR process generation.

The current target is the initial runtime binding:

- Hermes Agent runs as the agent backend.
- Open WebUI runs as the chat frontend.
- Open WebUI connects to Hermes through Hermes' OpenAI-compatible API server.
- Hermes is preconfigured for the OpenAI Codex / ChatGPT subscription path.
- A first vertical Hermes skill and system identity are included for HR onboarding and psychometric workflows.

## Architecture

```mermaid
flowchart LR
  U["User"] --> W["Open WebUI :3000"]
  W -->|"OpenAI-compatible API\nhttp://hermes:8642/v1"| H["Hermes Agent gateway"]
  H --> S["HR onboarding psychometrics skill"]
  H --> C["OpenAI Codex OAuth"]
  H --> FS["/workspace and Hermes data"]
```

Hermes is the runtime that owns tools, files, memory, and skills. Open WebUI is only the frontend. This matters because any terminal/file/browser tool call runs where the Hermes gateway runs.

## First Run

```bash
cp .env.example .env
openssl rand -hex 32
```

Paste one generated value into `HERMES_API_SERVER_KEY` and another into `WEBUI_SECRET_KEY` in `.env`, then run:

```bash
chmod +x scripts/*.sh
./scripts/bootstrap-local.sh
```

Open:

- Open WebUI: `http://localhost:3000`
- Hermes API health: `http://localhost:8642/health`
- Hermes dashboard, if enabled with an auth-capable dashboard setup: `http://localhost:9119`

The first Open WebUI user becomes the admin user.

## OpenAI Codex Subscription Setup

The stack follows the working pattern in `/Users/ekolivero/Documents/architettura`: Hermes uses `model.provider: openai-codex` and authenticates through a device-code OAuth flow against your OpenAI/ChatGPT account.

After the containers are built, run:

```bash
docker compose run --rm hermes hermes auth add openai-codex --type oauth --no-browser
docker compose restart hermes
```

The command prints a URL/device code. Complete it in the browser with the OpenAI account that has the Codex subscription. Hermes stores the credential in `.data/hermes/auth.json`.

The initial Hermes config is copied from [hermes/config.yaml](/Users/ekolivero/Documents/coach-os/hermes/config.yaml):

```yaml
model:
  provider: openai-codex
  default: gpt-5.5
```

If the Codex model catalog changes, run `docker compose run --rm hermes hermes model` and choose OpenAI Codex again.

## Real Model Test

After OAuth login:

```bash
curl http://localhost:8642/v1/chat/completions \
  -H "Authorization: Bearer $(grep HERMES_API_SERVER_KEY .env | cut -d= -f2)" \
  -H "Content-Type: application/json" \
  -d '{"model":"hermes-agent","stream":false,"messages":[{"role":"user","content":"Rispondi solo: OK"}]}'
```

## Verify

```bash
./scripts/verify-stack.sh
```

Expected checks:

- `GET /health` returns status OK.
- `GET /v1/models` returns the Hermes model advertised to Open WebUI.
- `docker compose ps` shows both `coach-os-hermes` and `coach-os-open-webui`.

## Skills

Custom skills live in [skills](/Users/ekolivero/Documents/coach-os/skills) and are mounted into Hermes at `/workspace/skills`. Hermes loads them through:

```yaml
skills:
  external_dirs:
    - /workspace/skills
```

The first included skill is [hr-onboarding-psychometrics](/Users/ekolivero/Documents/coach-os/skills/hr-onboarding-psychometrics/SKILL.md).

## Questionnaire Protocol

Coach OS uses a small protocol between Hermes skills and the patched Open WebUI frontend.

Closed questions are emitted by Hermes as:

```text
COACHOS_QUESTION_START
{
  "type": "coachos.question",
  "id": "idiots-q1",
  "mode": "single_choice",
  "question": "Quando devi decidere in fretta, cosa fai di solito?",
  "options": [
    { "label": "Agisco e poi correggo se serve", "value": "red" },
    { "label": "Coinvolgo qualcuno e ne parlo", "value": "yellow" }
  ],
  "input": "disabled"
}
COACHOS_QUESTION_END
```

The custom Open WebUI runtime in [docker/open-webui/coachos-questionnaire.js](/Users/ekolivero/Documents/coach-os/docker/open-webui/coachos-questionnaire.js) hides the protocol block, renders answer buttons, disables the normal composer while a closed question is active, and sends the selected option back to Hermes as:

```text
Risposta: Agisco e poi correggo se serve

[coachos_answer {"question_id":"idiots-q1","value":"red","label":"Agisco e poi correggo se serve"}]
```

Open questions use `mode: "free_text"` and `input: "enabled"`, so the normal chat composer remains available.

## Notes on File Attachments

Open WebUI can accept uploads, but a production-grade workflow for IFC or other structured files should not rely only on default chat attachment handling. The next implementation step is to customize Open WebUI so uploaded files are persisted into a shared workspace path and passed to Hermes with a stable file reference.

This repo already mounts `./workspace` into both containers at `/workspace` and creates `workspace/uploads` during bootstrap. That is the intended bridge for the next file-ingestion pass.

## References

- Local reference implementation: `/Users/ekolivero/Documents/architettura`
- Hermes Open WebUI integration: https://hermes-agent.nousresearch.com/docs/user-guide/messaging/open-webui/
- Hermes Docker docs: https://hermes-agent.nousresearch.com/docs/user-guide/docker/
- Hermes Codex app-server runtime: https://hermes-agent.nousresearch.com/docs/user-guide/features/codex-app-server-runtime
- Hermes AI providers: https://hermes-agent.nousresearch.com/docs/integrations/providers
