from flask import Flask, jsonify, render_template, request
import os
import blocker

app = Flask(__name__)

# --- Pages ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/add.html")
def add_page():
    return render_template("add.html")

@app.route("/view.html")
def view_page():
    return render_template("view.html")

@app.route("/track.html")
def track_page():
    return render_template("track.html")

@app.route("/summary.html")
def summary_page():
    return render_template("summary.html")

# --- API ---
@app.route("/api/sites", methods=["GET"])
def get_sites():
    return jsonify(blocker.BLOCK_LIST)

@app.route("/api/sites", methods=["POST"])
def add_site():
    data = request.get_json()
    site = data.get("site")
    if site:
        updated = blocker.add_site(site)
        return jsonify({"success": True, "blocked": updated})
    return jsonify({"success": False, "message": "No site provided"}), 400

@app.route("/api/sites/<site>", methods=["DELETE"])
def remove_site(site):
    updated = blocker.remove_site(site)
    return jsonify({"success": True, "blocked": updated})

@app.route("/api/block_all", methods=["POST"])
def block_all():
    blocked = blocker.block_sites()
    return jsonify({"success": True, "blocked": blocked})

@app.route("/api/unblock_all", methods=["POST"])
def unblock_all():
    blocker.unblock_sites()
    return jsonify({"success": True, "blocked": []})

@app.route("/api/total_time", methods=["GET"])
def total_time():
    return jsonify({"total_time": blocker.get_total_blocked_time()})

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("❌ Please run as root: sudo python3 server.py")
        exit(1)
    app.run(host="0.0.0.0", port=5000)
