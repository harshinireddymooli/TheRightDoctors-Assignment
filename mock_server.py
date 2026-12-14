
from flask import Flask, request, jsonify
import time

app = Flask(__name__)

@app.route("/v1/chat/completions", methods=["POST"])
def chat_completions():

    data = request.get_json()

    print("Received request from Python client.")

    # Simulate a model taking 45 seconds

    return jsonify({
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "The study found that Drug X improved outcomes in 40% of patients with severe cardiac failure, although nausea was reported."
                }
            }
        ]
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
