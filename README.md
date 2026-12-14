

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



