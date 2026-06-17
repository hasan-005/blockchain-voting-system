import json
import os
import hashlib
import json
from datetime import datetime
def load_json(filepath):

    if not os.path.exists(filepath):
        return []

    with open(filepath, "r") as file:
        return json.load(file)

def save_json(filepath, data):

    with open(filepath, "w") as file:
        json.dump(data, file, indent=4)

def create_vote_block(
    voter_id,
    candidate_id,
    vote_type
):

    blockchain = load_json(
        "data/blockchain.json"
    )

    previous_hash = "0"

    if len(blockchain) > 0:
        previous_hash = blockchain[-1]["hash"]

    block = {
        "index": len(blockchain) + 1,
        "timestamp": str(datetime.now()),
        "vote_type": vote_type,
        "voter_id": voter_id,
        "candidate_id": candidate_id,
        "previous_hash": previous_hash
    }

    block_string = json.dumps(
        block,
        sort_keys=True
    )

    block["hash"] = hashlib.sha256(
        block_string.encode()
    ).hexdigest()

    blockchain.append(block)

    save_json(
        "data/blockchain.json",
        blockchain
    )

    return block