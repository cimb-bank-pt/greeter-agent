# aix-agent-greeter

A small Athena agent. It replies with one short greeting in the language the user writes in,
and does nothing else.

- Google ADK `LlmAgent` on Cloud Run (asia-southeast2).
- All model calls go through the central LiteLLM gateway (`aix-infra-litellm`) with the
  agent's own key. The agent has no direct Vertex AI access.
- The platform owns the infrastructure: the agent's account, its LiteLLM key and its Cloud Run
  manifest live in `athena-platform` (Control Tower stages 8 and 12). This repo has only code.

## API

| Method | Path       | Body / answer |
|--------|------------|---------------|
| GET    | `/health`  | `{"status": "ok", "service": "aix-agent-greeter", "revision": "<K_REVISION>"}` |
| POST   | `/v1/chat` | in: `{"session_id", "user_id"?, "message"}` · out: `{"session_id", "response", "status"}` |

`status` is `success` or `error`. On `error` the HTTP code is 502.

## Run and test locally

```bash
uv sync
uv run pytest
uv run ruff check .
cp .env.example .env    # set LITELLM_BASE_URL and LITELLM_API_KEY for a real model
uv run uvicorn app.fast_api_app:app --port 8080 --reload
```

## Release

Releases go through Control Tower. A tag `staging-v<version>` builds and deploys to testing.
A tag `prod-v<version>` promotes the same image to production. `evals/cases.yaml` ships in the
same commit; the Control Tower eval runner uses it.
