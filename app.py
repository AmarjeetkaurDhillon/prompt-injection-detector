from flask import Flask, render_template, request, jsonify
from detector import detect_injection, batch_detect
from datetime import datetime

app = Flask(__name__)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/detect", methods=["POST"])
def detect():
    text = request.form.get("text", "").strip()

    if not text:
        return render_template("index.html", error="Please enter some text to analyse.")

    result = detect_injection(text)

    return render_template(
        "result.html",
        result=result,
        analysed_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )


@app.route("/api/detect", methods=["POST"])
def api_detect():
    data = request.get_json()
    if not data or "text" not in data:
        return jsonify({"error": "Missing text field"}), 400

    text = data["text"]
    result = detect_injection(text)
    return jsonify(result)


@app.route("/api/batch", methods=["POST"])
def api_batch():
    data = request.get_json()
    if not data or "texts" not in data:
        return jsonify({"error": "Missing texts field"}), 400

    results = batch_detect(data["texts"])
    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)