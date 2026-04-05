from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import json
import uuid
import csv
import io
from datetime import datetime, timedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "un1fy-content-repurposer-secret-2024")

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

def load_history():
    hist_file = os.path.join(DATA_DIR, "history.json")
    if os.path.exists(hist_file):
        with open(hist_file, "r") as f:
            return json.load(f)
    return []

def save_history(history):
    with open(os.path.join(DATA_DIR, "history.json"), "w") as f:
        json.dump(history, f, indent=2)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

def extract_key_points(content):
    sentences = content.replace("!", ".").replace("?", ".").split(".")
    return [s.strip() for s in sentences if len(s.strip()) > 20][:5]

def generate_hashtags(topic):
    base = topic.split()[0].replace(" ", "")
    return f"#{base} #trending #viral #mustread #inspiration #motivation #knowledge #tips #hacks #growth"

def repurpose_content(content, content_type="blog"):
    words = content.split()
    topic = " ".join(words[:8]) if len(words) > 8 else content[:50]
    key_points = extract_key_points(content)

    twitter_thread = f"""🧵 THREAD: {topic}

1/ I've been thinking about {topic} and here's what I've learned:

2/ {key_points[0] if key_points else 'This is a game-changer for the industry'}

3/ {key_points[1] if len(key_points) > 1 else 'The data supports a new approach'}

4/ {key_points[2] if len(key_points) > 2 else 'Early adopters are seeing significant results'}

5/ Want to dive deeper? Here's my full take on this topic.

What's your experience been? Reply below! 👇

#{topic.split()[0].replace(' ', '')} #Thread"""

    linkedin_post = f"""I've spent a lot of time researching {topic}, and here are my key takeaways:

✅ {key_points[0] if key_points else 'This is a game-changer for the industry'}

✅ {key_points[1] if len(key_points) > 1 else 'The data supports a new approach'}

✅ {key_points[2] if len(key_points) > 2 else 'Early adopters are seeing significant results'}

The bottom line? We need to rethink how we approach this.

I'd love to hear your perspective. What's been your experience with {topic}?

#Leadership #Innovation #{topic.split()[0].replace(' ', '')} #Business"""

    instagram_caption = f"""✨ {topic} ✨

Here's something I wish more people knew about this topic...

{key_points[0] if key_points else 'This changes everything.'}

Save this post for later and share with someone who needs to see this! 📌

Drop a 🔥 if you found this helpful!

.
.
.
{generate_hashtags(topic)}"""

    youtube_description = f"""In this video, I break down everything you need to know about {topic}.

📌 What You'll Learn:
• Key insights about {topic}
• Actionable strategies you can implement today
• Common mistakes to avoid
• Pro tips from industry experts

⏰ Timestamps:
0:00 - Introduction
1:30 - What is {topic}?
3:45 - Key Strategies
7:00 - Common Mistakes
10:15 - Pro Tips
12:30 - Conclusion

🔗 Resources Mentioned:
[Add your links here]

👍 If you found this helpful, please LIKE and SUBSCRIBE!

#{topic.replace(' ', '')} #Tutorial #HowTo"""

    newsletter = f"""Subject: The truth about {topic} (you need to read this)

Hey [Name],

I want to share something with you that I think will change how you think about {topic}.

Here's the thing most people get wrong...

{key_points[0] if key_points else 'Most people are approaching this all wrong.'}

But here's what actually works:

{key_points[1] if len(key_points) > 1 else 'The key is to focus on what matters most.'}

I've put together a quick breakdown of the 3 most important things you need to know:

1. {key_points[2] if len(key_points) > 2 else 'Start with the fundamentals'}
2. {key_points[3] if len(key_points) > 3 else 'Build consistency before scaling'}
3. {key_points[4] if len(key_points) > 4 else 'Measure what matters'}

Want to dive deeper? Reply to this email and let me know what specific aspect you'd like me to cover next.

Talk soon,
[Your Name]

P.S. If you found this valuable, forward it to a friend who'd benefit from reading it."""

    tiktok_script = f"""🎬 TIKTOK SCRIPT: {topic}

[HOOK - 0:00-0:03]
"Stop scrolling if you want to know the truth about {topic}"

[SETUP - 0:03-0:10]
"Most people have no idea about this, but..."

[VALUE - 0:10-0:30]
"{key_points[0] if key_points else 'Here is what you need to know'}"

[ELABORATE - 0:30-0:45]
"And here's the crazy part - {key_points[1] if len(key_points) > 1 else 'this changes everything'}"

[CTA - 0:45-0:60]
"Follow for more content like this and comment your thoughts below!"

📝 Caption: {topic} explained in 60 seconds 🤯 #{topic.split()[0].replace(' ', '')} #fyp #learnontiktok"""

    return {
        "twitter_thread": twitter_thread,
        "linkedin_post": linkedin_post,
        "instagram_caption": instagram_caption,
        "youtube_description": youtube_description,
        "newsletter": newsletter,
        "tiktok_script": tiktok_script
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        users_file = os.path.join(DATA_DIR, "users.json")
        users = {}
        if os.path.exists(users_file):
            with open(users_file, "r") as f:
                users = json.load(f)
        for uid, user in users.items():
            if user["email"] == email and user["password"] == password:
                session["user_id"] = uid
                session["user_name"] = user["name"]
                return redirect(url_for("dashboard"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        if not all([name, email, password]):
            return render_template("register.html", error="All fields required")
        users_file = os.path.join(DATA_DIR, "users.json")
        users = {}
        if os.path.exists(users_file):
            with open(users_file, "r") as f:
                users = json.load(f)
        for uid, user in users.items():
            if user["email"] == email:
                return render_template("register.html", error="Email already registered")
        user_id = str(uuid.uuid4())
        users[user_id] = {"name": name, "email": email, "password": password, "created_at": datetime.now().isoformat(), "plan": "free"}
        with open(users_file, "w") as f:
            json.dump(users, f, indent=2)
        session["user_id"] = user_id
        session["user_name"] = name
        return redirect(url_for("dashboard"))
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    history = load_history()
    user_id = session["user_id"]
    user_history = [h for h in history if h.get("user_id") == user_id]
    total = len(user_history)
    return render_template("dashboard.html", total=total, recent=user_history[:10])

@app.route("/repurpose", methods=["GET", "POST"])
@login_required
def repurpose():
    if request.method == "POST":
        content = request.form.get("content", "")
        content_type = request.form.get("content_type", "blog")
        if not content.strip():
            return render_template("repurpose.html", error="Please provide content")
        result = repurpose_content(content, content_type)
        history = load_history()
        entry = {"id": str(uuid.uuid4()), "user_id": session["user_id"], "content_type": content_type, "preview": content[:100] + "...", "timestamp": datetime.now().isoformat(), "platforms": list(result.keys()), "results": result}
        history.insert(0, entry)
        save_history(history)
        return render_template("repurpose.html", result=result, content_type=content_type, success=True)
    return render_template("repurpose.html")

@app.route("/history")
@login_required
def history_page():
    history = load_history()
    user_history = [h for h in history if h.get("user_id") == session["user_id"]]
    return render_template("history.html", history=user_history)

@app.route("/api/repurpose", methods=["POST"])
@login_required
def api_repurpose():
    data = request.get_json()
    content = data.get("content", "")
    content_type = data.get("content_type", "blog")
    if not content.strip():
        return jsonify({"error": "Content required"}), 400
    result = repurpose_content(content, content_type)
    return jsonify({"result": result})

@app.route("/pricing")
def pricing():
    return render_template("pricing.html")

@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    users_file = os.path.join(DATA_DIR, "users.json")
    users = {}
    if os.path.exists(users_file):
        with open(users_file, "r") as f:
            users = json.load(f)
    user = users.get(session["user_id"], {})
    if request.method == "POST":
        users[session["user_id"]]["name"] = request.form.get("name", user.get("name", ""))
        users[session["user_id"]]["brand_voice"] = request.form.get("brand_voice", "professional")
        with open(users_file, "w") as f:
            json.dump(users, f, indent=2)
        return render_template("settings.html", user=users[session["user_id"]], success=True)
    return render_template("settings.html", user=user)

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  Un1fy AI Content Repurposer")
    print("  Running at: http://localhost:5002")
    print("="*60 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5002)
