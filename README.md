

\# PubMed Clinical Outcome Summarizer



\## Project Overview



A Python-based application that processes PubMed-style research article data, cleans inconsistent JSON records, and generates one-sentence clinical outcome summaries using a locally hosted Llama 3.3 70B model through a vLLM-compatible API.



\## Features



\- Loads and processes JSON article records.

\- Handles missing, null, and inconsistent fields.

\- Supports alternate field names such as `ArticleTitle`, `title`, `abstract\_text`, and `Abstract`.

\- Skips records with missing or invalid abstracts.

\- Sends requests to a local LLM API using HTTP POST.

\- Handles connection failures, timeouts, and server errors.

\- Implements bounded retry handling.

\- Saves summaries and processing errors in a JSON output file.



\## Project Structure



```text

TheRightDoctors\_Assignment/

│

├── pubmed\_summarizer.py

├── pubmed\_data.json

├── requirements.txt

├── README.md

└── .gitignore

```



\## Requirements



\- Python 3.10 or above

\- Requests

\- Access to a compatible LLM API endpoint



Install dependencies:



```bash

pip install -r requirements.txt

```



\## Configuration



The script uses the following default API endpoint:



```python

API\_URL = "http://192.168.1.100:8000/v1/chat/completions"

```



Model:



```python

MODEL = "meta-llama/Llama-3.3-70B-Instruct"

```



The API URL and model should match the server deployment configuration.



If authentication is required, configure the `OPENAI\_API\_KEY` environment variable.



\## Input



The application reads article records from:



```text

pubmed\_data.json

```



It supports alternate field names and handles missing titles and abstracts.



\## Execution



Run:



```bash

python pubmed\_summarizer.py

```



\## Output



The generated results are saved to:



```text

pubmed\_summaries.json

```



Each record contains its processing status:



\- `success`: Summary generated successfully.

\- `failed`: API request failed.

\- `skipped`: Article data was invalid or its abstract was missing.



\## Timeout and Retry Handling



The application uses:



```python

TIMEOUT = (5, 90)

```



This allows up to 5 seconds for connection establishment and 90 seconds of socket inactivity while waiting for a response.



Temporary connection failures and selected server errors are retried up to three times with exponential backoff.



A 45-second model response is within the configured read timeout.



\## Testing



The application was tested using a local Flask mock API.



The mock API returned OpenAI-compatible response JSON to verify:



\- Successful HTTP POST requests.

\- Response parsing.

\- Summary generation flow.

\- Missing abstract handling.

\- Connection failure and retry handling.



The actual company-hosted Llama API could not be tested without network access to the private endpoint.



\## Notes



The mock API is only for local testing. Production execution requires access to the configured LLM server.



The DGX Spark and vLLM deployment configuration must be matched to the actual model format, available memory, and server version.



\## DGX Spark Deployment (vLLM)



\### Deployment assumptions



The following configuration is a proposed starting point for a 128 GB NVIDIA DGX Spark using an NVFP4-quantized Llama 3.3 70B checkpoint. It must be validated against the installed DGX OS, vLLM version, model availability, and hardware.



\### Docker deployment



```bash

export MODEL=nvidia/Llama-3.3-70B-Instruct-FP4



docker pull --platform linux/aarch64 vllm/vllm-openai:v0.12.0



docker run -d \\

&#x20; --name llama33-70b \\

&#x20; --restart unless-stopped \\

&#x20; --gpus all \\

&#x20; --ipc=host \\

&#x20; --ulimit memlock=-1 \\

&#x20; --ulimit stack=67108864 \\

&#x20; -p 8000:8000 \\

&#x20; -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \\

&#x20; vllm/vllm-openai:v0.12.0 \\

&#x20; vllm serve "$MODEL" \\

&#x20;   --host 0.0.0.0 \\

&#x20;   --port 8000 \\

&#x20;   --served-model-name meta-llama/Llama-3.3-70B-Instruct \\

&#x20;   --dtype auto \\

&#x20;   --kv-cache-dtype fp8 \\

&#x20;   --tensor-parallel-size 1 \\

&#x20;   --max-model-len 4096 \\

&#x20;   --max-num-seqs 1 \\

&#x20;   --max-num-batched-tokens 2048 \\

&#x20;   --gpu-memory-utilization 0.80

```



\### OOM prevention strategy



\- Use a quantized NVFP4 checkpoint instead of loading the full-precision 70B model.

\- Limit maximum context length to 4096 tokens.

\- Limit concurrent sequences to one.

\- Limit batched tokens to 2048.

\- Set GPU memory utilization to 0.80, leaving some memory headroom.

\- Monitor memory consumption and server logs during startup and inference.



These settings reduce memory pressure but do not guarantee OOM prevention. Validate model compatibility, available unified memory, and vLLM support before production use.



\### Important validation note



The deployment command is a proposed configuration and has not been executed on the company's DGX Spark. The actual model checkpoint, container image compatibility, and server configuration must be confirmed on the target machine.



