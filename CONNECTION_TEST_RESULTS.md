# GWU Azure OpenAI connectivity tests

Execution time (America/New_York): 2026-10-23T14:14:17-04:00

- Resource: `gw-sb-05`
- Endpoint: `https://gw-sb-05.openai.azure.com/`
- Python: `3.11.16`
- Interpreter: `/Users/norhelia/Desktop/Fall 2026/Business Pacticum/IQ12 2.0/.venv/bin/python`
- openai: `3.37.0`
- ipykernel: `7.4.0`
- Executed notebook code cells individually in the local `iq12-2` Jupyter kernel.
- API key obtained from the inherited environment; never printed or saved.
- SDK retries and HTTP redirects disabled; outbound API requests restricted to the assigned host and the three approved paths.

## Results

### Chat Completions

```json
{
  "status": "failed",
  "error_type": "RuntimeError",
  "cause_type": null,
  "request_attempts": 1,
  "total_request_attempts": 1,
  "test": "Chat Completions",
  "model": "gpt-5-nano"
}
```

### Responses API

```json
{
  "status": "success",
  "validation": {
    "nonempty_text": true,
    "output_characters": 790,
    "response_status": "completed"
  },
  "request_attempts": 1,
  "total_request_attempts": 2,
  "test": "Responses API",
  "model": "gpt-5-mini"
}
```

### Embeddings

```json
{
  "status": "success",
  "validation": {
    "dimensions": 1536,
    "finite_numeric_values": true
  },
  "request_attempts": 1,
  "total_request_attempts": 3,
  "test": "Embeddings",
  "model": "text-embedding-3-small"
}
```

## Installation notes

The initial restricted pip attempt could not resolve pypi.org. Installation succeeded with approved network access. `pip check` passed.
Kernel registration initially warned that the user IPython directory was not writable. Test execution uses a workspace-local IPython directory inside `.venv`.
Only the connectivity packages and their required dependencies were installed, inside `.venv`.
Notebook outputs remain cleared; this report contains validation summaries rather than raw responses, request headers, or exception bodies.
No application components, RAG, Goal Prompt changes, Codex configuration changes, or Git operations were performed.
Additional API requests require new approval.

## Interpretation and request budget

- Exactly three request attempts were recorded, one per approved test. No tests were retried.
- Responses API: authentication succeeded; the request completed with 790 nonempty output characters.
- Embeddings: authentication succeeded; the response contained 1,536 finite numeric values.
- Chat Completions: one attempt ended with `RuntimeError`; a visible haiku was not verified. The notebook contains an explicit RuntimeError guard for an empty visible response. This is a possible explanation, but the exception message, HTTP status, finish reason, and token usage were not retained, so the cause is not confirmed. No authentication or rate-limit error was reported for this test.
- Resource authentication is confirmed by the two successful tests. Chat-specific authentication was not independently captured.
- No HTTP 429 rate-limit errors were reported. No automatic retry or additional diagnostic API request was made.
- Jupyter emitted a warning about unencrypted local TCP kernel communication. The kernel used the default loopback interface; Azure API requests used HTTPS. The test kernel has been shut down.

## Installed package versions

These packages are installed only in the IQ12 2.0 virtual environment; pip and setuptools were already present.

```text
annotated-types==0.8.0
anyio==4.15.1
appnope==1.0.0
asttokens==3.0.2
comm==0.2.3
debugpy==1.8.22
executing==2.3.0
h11==0.16.0
httpcore2==2.16.0
httpx2==2.16.0
idna==3.20
ipykernel==7.4.0
ipython==9.17.1
ipython_pygments_lexers==1.1.1
jedi==0.20.1
jiter==0.18.0
jupyter_client==8.10.0
jupyter_core==5.9.1
matplotlib-inline==0.2.2
nest-asyncio2==1.7.4
openai==3.37.0
packaging==26.3
parso==0.8.7
pexpect==4.9.0
pip==26.2.1
platformdirs==4.13.5
prompt_toolkit==3.0.53
psutil==7.2.2
ptyprocess==0.7.0
pure_eval==0.2.4
pydantic==2.14.1
pydantic_core==2.50.1
Pygments==2.21.0
python-dateutil==3.0.0
pyzmq==27.2.0
setuptools==84.0.0
six==1.17.0
sniffio==1.3.1
stack-data==0.6.3
tornado==6.6
traitlets==5.16.1
truststore==0.10.5
typing-inspection==0.4.4
typing_extensions==4.16.0
tzdata==2026.5
wcwidth==0.9.3
```

## Chat Completions diagnosis and approved correction

The prior diagnostic retest preserved the original 1,600-token limit. Azure accepted the request, returned one choice, and reported `finish_reason="length"`, zero visible content characters, 1,600 completion tokens, all 1,600 of them reasoning tokens, and 1,623 total tokens. No refusal, filtering, or SDK exception was reported. The completion budget was exhausted before visible output. This explains the diagnostic retest and strongly supports the same cause for the original RuntimeError, whose detailed metadata was not retained.

### One-request verification with 4,000-token limit

Execution time (America/New_York): 2026-10-23T16:13:35-04:00

Only the Chat Completions max_completion_tokens parameter was changed from 1600 to 4000. The resource (`gw-sb-05`), endpoint, model (`gpt-5-nano`), API version (`2024-12-01-preview`), original prompt, other request parameters, and diagnostic handling were preserved. Responses API and Embeddings cells were unchanged and were not executed.

```json
{
  "resource": "gw-sb-05",
  "model": "gpt-5-nano",
  "api_accepted": true,
  "request_outcome": "success",
  "validation_outcome": "passed",
  "failure_category": null,
  "http_status": null,
  "sdk_exception_class": null,
  "local_exception_class": null,
  "choice_count": 1,
  "finish_reason": "stop",
  "visible_content_length": 66,
  "prompt_tokens": 23,
  "completion_tokens": 535,
  "total_tokens": 558,
  "reasoning_tokens": 512,
  "refusal_present": false,
  "content_filtered": false,
  "filter_metadata_present": true,
  "request_attempts": 1,
  "max_completion_tokens": 4000,
  "python": "3.11.16",
  "interpreter": "/Users/norhelia/Desktop/Fall 2026/Business Pacticum/IQ12 2.0/.venv/bin/python",
  "nonempty_text": true,
  "nonempty_line_count": 3,
  "expected_haiku_format": true
}
```

Generated text (credential-redacted if needed):

```text
Servers hum softly
Data rivers flow in code
Queries spark the dawn
```

The API request and local visible-output validation passed. See the generated text above for haiku content; the line-count field checks its three-line format, not poetic quality or syllable counts.

Exactly one request attempt was made for this verification. Retries and redirects were disabled. No credentials, full response objects, request headers, or raw exception bodies were recorded. The test used the IQ12 2.0 Python 3.11 virtual environment.
