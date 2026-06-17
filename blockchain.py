import hashlib
import json
from datetime import datetime

import app
from utils import load_json

class Blockchain:

    def __init__(self):

        self.chain = []

        self.create_genesis_block()

    def create_genesis_block(self):

        block = {
            "index": 0,
            "timestamp": str(datetime.now()),
            "data": "Genesis Block",
            "previous_hash": "0"
        }

        block["hash"] = self.calculate_hash(block)

        self.chain.append(block)

    def calculate_hash(self, block):

        block_string = json.dumps(
            block,
            sort_keys=True
        ).encode()

        return hashlib.sha256(
            block_string
        ).hexdigest()

    def add_vote_block(
        self,
        voter_id,
        candidate_id,
        vote_type
    ):

        previous_block = self.chain[-1]

        block = {
            "index": len(self.chain),
            "timestamp": str(datetime.now()),
            "vote_type": vote_type,
            "voter_id": voter_id,
            "candidate_id": candidate_id,
            "previous_hash": previous_block["hash"]
        }

        block["hash"] = self.calculate_hash(block)

        self.chain.append(block)

        return block
    
@app.route("/validate-chain")
def validate_chain():

    blockchain = load_json("data/blockchain.json")

    for i in range(1, len(blockchain)):

        current = blockchain[i]
        previous = blockchain[i - 1]

        if current["previous_hash"] != previous["hash"]:
            return "❌ Blockchain Tampered"

    return "✅ Blockchain Valid"