from utils import load_json

VOTERS_FILE = "data/voters_master.json"

def verify_voter(voter_id, name, dob):

    voters = load_json(VOTERS_FILE)

    for voter in voters:

        if (
            voter["voter_id"] == voter_id and
            voter["name"].lower() == name.lower() and
            voter["dob"] == dob
        ):
            return voter

    return None