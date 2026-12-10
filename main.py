from flask import Flask

app = Flask(__name__)


@app.get("/chao")
def chao():
    return "chao"


@app.get("/live")
def health_live():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
