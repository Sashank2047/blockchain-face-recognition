"""
Blockchain utilities — connects to Ganache if running, otherwise stores
SHA-256 hashes locally (simulated mode).
"""
import hashlib
import json
import os
from django.conf import settings

# ── Try to connect to Ganache ─────────────────────────────────────────────────
try:
    from web3 import Web3
    _w3 = Web3(Web3.HTTPProvider(settings.GANACHE_URL))
    BLOCKCHAIN_ENABLED = _w3.is_connected()
except Exception:
    BLOCKCHAIN_ENABLED = False
    _w3 = None

# Simple in-memory ledger fallback (for demo without Ganache)
_simulated_ledger: list[dict] = []


def sha256_hash(value: str) -> str:
    """Return hex SHA-256 digest of the given string."""
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def store_record_hash(aadhar: str, crime_type: str, description: str, crime_date: str) -> dict:
    """
    Hash each field and attempt to store on Ganache.
    Returns a dict with hash values and a tx (transaction hash or simulated id).
    """
    h_aadhar = sha256_hash(aadhar)
    h_type   = sha256_hash(crime_type)
    h_desc   = sha256_hash(description)
    h_date   = sha256_hash(crime_date)

    tx_hash = ''
    status  = 'simulated'

    if BLOCKCHAIN_ENABLED and _w3:
        try:
            account = _w3.eth.accounts[0]
            # Store as a simple ETH transaction with data payload
            payload = json.dumps({
                'aadhar': h_aadhar,
                'type':   h_type,
                'desc':   h_desc,
                'date':   h_date,
            })
            tx = _w3.eth.send_transaction({
                'from':  account,
                'to':    account,
                'value': 0,
                'data':  _w3.to_hex(text=payload),
                'gas':   200000,
            })
            tx_hash = tx.hex()
            status  = 'stored'
        except Exception as e:
            # Ganache connected but tx failed — fall back to simulated
            status = 'simulated'

    # Also keep a local log
    record = {
        'aadhar_blk': h_aadhar,
        'type_blk':   h_type,
        'desc_blk':   h_desc,
        'date_blk':   h_date,
        'tx':         tx_hash,
        'status':     status,
    }
    _simulated_ledger.append(record)

    return record


def verify_record_hash(aadhar: str, crime_type: str, description: str,
                        crime_date: str, stored_hash: str) -> bool:
    """Verify that the current data still matches the stored hash."""
    combined = aadhar + crime_type + description + crime_date
    current_hash = sha256_hash(combined)
    return current_hash == stored_hash


def get_blockchain_status() -> dict:
    return {
        'connected': BLOCKCHAIN_ENABLED,
        'url': settings.GANACHE_URL,
        'ledger_size': len(_simulated_ledger),
    }
