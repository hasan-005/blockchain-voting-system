
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash
from utils import load_json, save_json
from otp_service import generate_otp, send_otp
import os
import base64
from flask import session
from utils import create_vote_block
from utils import create_vote_block
app = Flask(__name__)
app.secret_key = "blockchain_voting_secret_key"

app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
app.secret_key = "blockchain_voting_secret_key"

# Home Page
@app.route("/")
def home():
    return render_template("home.html")


# Registration Page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        voter_id = request.form["voter_id"]
        name = request.form["name"]
        dob = request.form["dob"]
        email = request.form["email"]
        password = request.form["password"]

        voters = load_json("data/voters_master.json")

        voter_found = None

        for voter in voters:

            if (
                voter["voter_id"] == voter_id
                and voter["name"].lower() == name.lower()
                and voter["dob"] == dob
            ):
                voter_found = voter
                break

        if not voter_found:
            return "Invalid Voter Details"

        if voter_found["registered"]:
            return "Already Registered"

        otp = generate_otp()

        send_otp(email, otp)

        session["otp"] = otp

        session["pending_user"] = {
            "voter_id": voter_id,
            "name": name,
            "dob": dob,
            "email": email,
            "password": password,
            "mla_constituency": voter_found["mla_constituency"],
            "mp_constituency": voter_found["mp_constituency"]
        }

        return redirect("/verify-otp")

    return render_template("register.html")




@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():

    if request.method == "POST":

        entered_otp = request.form["otp"]

        if entered_otp == session.get("otp"):

            # Remove OTP only
            session.pop("otp", None)

            return redirect("/face-capture")

        return "Invalid OTP"

    return render_template("verify_otp.html")

# Login Page
from werkzeug.security import check_password_hash


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        voter_id = request.form["voter_id"]
        password = request.form["password"]

        users = load_json("data/users.json")

        for user in users:

            if user["voter_id"] == voter_id:

                if check_password_hash(
                    user["password_hash"],
                    password
                ):

                    session["user"] = user

                    return redirect("/dashboard")

        return "Invalid Credentials"

    return render_template("login.html")

@app.route("/face-capture")
def face_capture():
    return render_template("face_capture.html")

@app.route("/save-face", methods=["POST"])
def save_face():

    pending_user = session.get("pending_user")

    if not pending_user:
        return redirect("/register")

    image_data = request.form["imageData"]

    image_data = image_data.split(",")[1]

    image_bytes = base64.b64decode(image_data)

    voter_id = pending_user["voter_id"]

    os.makedirs("uploads/faces", exist_ok=True)

    image_path = f"uploads/faces/{voter_id}.png"

    with open(image_path, "wb") as f:
        f.write(image_bytes)

    users = load_json("data/users.json")
    voters = load_json("data/voters_master.json")

    users.append({
        "voter_id": pending_user["voter_id"],
        "name": pending_user["name"],
        "email": pending_user["email"],
        "password_hash": generate_password_hash(
            pending_user["password"]
        ),
        "face_image": image_path,
        "mla_constituency": pending_user["mla_constituency"],
        "mp_constituency": pending_user["mp_constituency"]
    })

    for voter in voters:

        if voter["voter_id"] == pending_user["voter_id"]:
            voter["registered"] = True
            break

    save_json("data/users.json", users)
    save_json("data/voters_master.json", voters)

    session.pop("pending_user", None)

    return redirect("/login")


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        user=session["user"]
    )

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        admin = load_json("data/admin.json")

        if (
            username == admin["username"]
            and password == admin["password"]
        ):

            session["admin"] = True

            return redirect("/admin-dashboard")

        return "Invalid Admin Credentials"

    return render_template("admin_login.html")

@app.route("/admin-dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    return render_template(
        "admin_dashboard.html",
        election=election
    )

@app.route("/start-mla")
def start_mla():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    election["mla_status"] = "ACTIVE"

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/end-mla")
def end_mla():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    election["mla_status"] = "ENDED"

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/start-mp")
def start_mp():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    election["mp_status"] = "ACTIVE"

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/end-mp")
def end_mp():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    election["mp_status"] = "ENDED"

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/declare-results")
def declare_results():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    election["results_declared"] = True

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/admin-logout")
def admin_logout():

    session.pop("admin", None)

    return redirect("/admin-login")
@app.route("/vote-mla")
def vote_mla():

    if "user" not in session:
        return redirect("/login")

    election = load_json("data/elections.json")

    if election["mla_status"] != "ACTIVE":
        return "MLA Election Not Active"

    user = session["user"]

    candidates = load_json("data/candidates.json")

    constituency = user["mla_constituency"]

    mla_candidates = candidates["mla"].get(
        constituency,
        []
    )

    return render_template(
        "vote_mla.html",
        candidates=mla_candidates
    )




@app.route("/reset-elections")
def reset_elections():

    if "admin" not in session:
        return redirect("/admin-login")

    election = load_json("data/elections.json")

    # reset everything to initial state
    election["mla_status"] = "UPCOMING"
    election["mp_status"] = "UPCOMING"
    election["results_declared"] = False

    save_json(
        "data/elections.json",
        election
    )

    return redirect("/admin-dashboard")

@app.route("/submit-mla-vote", methods=["POST"])
def submit_mla_vote():

    if "user" not in session:
        return redirect("/login")

    user = session["user"]

    candidate_id = request.form["candidate_id"]

    vote_status = load_json(
        "data/vote_status.json"
    )

    voter_id = user["voter_id"]

    if voter_id not in vote_status:

        vote_status[voter_id] = {
            "mla_voted": False,
            "mp_voted": False
        }

    if vote_status[voter_id]["mla_voted"]:
        return "You Already Voted For MLA"

    """vote_status[voter_id]["mla_voted"] = True
    create_vote_block(
    voter_id,
    candidate_id,
    "MLA"
)

    save_json(
        "data/vote_status.json",
        vote_status
    )

    return "MLA Vote Submitted Successfully" """
    vote_status[voter_id]["mla_voted"] = True

    block = create_vote_block(
        voter_id,
        candidate_id,
        "MLA"
    )

    save_json(
        "data/vote_status.json",
        vote_status
    )

    return redirect(
        f"/receipt/{block['index']}"
    )

@app.route("/vote-mp")
def vote_mp():

    if "user" not in session:
        return redirect("/login")

    election = load_json("data/elections.json")

    if election["mp_status"] != "ACTIVE":
        return "MP Election Not Active"

    user = session["user"]

    candidates = load_json("data/candidates.json")

    constituency = user["mp_constituency"]

    mp_candidates = candidates["mp"].get(
        constituency,
        []
    )

    return render_template(
        "vote_mp.html",
        candidates=mp_candidates
    )

@app.route("/submit-mp-vote", methods=["POST"])
def submit_mp_vote():

    if "user" not in session:
        return redirect("/login")

    user = session["user"]

    voter_id = user["voter_id"]

    candidate_id = request.form["candidate_id"]

    vote_status = load_json(
        "data/vote_status.json"
    )

    if voter_id not in vote_status:

        vote_status[voter_id] = {
            "mla_voted": False,
            "mp_voted": False
        }

    if vote_status[voter_id]["mp_voted"]:
        return "You Have Already Voted For MP"

    vote_status[voter_id]["mp_voted"] = True

    save_json(
        "data/vote_status.json",
        vote_status
    )

    block = create_vote_block(
        voter_id,
        candidate_id,
        "MP"
    )

    return redirect(
        f"/receipt/{block['index']}"
    )



@app.route("/results")
def results():

    blockchain = load_json("data/blockchain.json")

    candidates = load_json("data/candidates.json")

    vote_count = {}

    for block in blockchain:

        if "candidate_id" not in block:
            continue

        candidate_id = block["candidate_id"]

        if candidate_id not in vote_count:
            vote_count[candidate_id] = 0

        vote_count[candidate_id] += 1

    return render_template(
        "results.html",
        vote_count=vote_count,
        candidates=candidates
    )

@app.route("/receipt/<int:block_id>")
def receipt(block_id):

    blockchain = load_json(
        "data/blockchain.json"
    )

    for block in blockchain:

        if block["index"] == block_id:

            return render_template(
                "receipt.html",
                block=block
            )

    return "Receipt Not Found"

if __name__ == "__main__":
    app.run(debug=True)
import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
