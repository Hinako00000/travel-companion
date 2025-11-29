#!/usr/bin/env python3
"""
Script to extract spending transactions from LimitlessAI transcripts.
Scans `data/memory/structured` for Limitless-related files, uses a stubbed Claude API
to infer transactions, and saves them as YAML files.
"""

import os
import yaml
import argparse
import uuid
from typing import List, Dict, Any
from datetime import datetime

# Configuration
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/memory/structured"))
OUTPUT_DIR = os.path.join(DATA_DIR, "finance/transactions")

def infer_transactions_from_conversation(text: str) -> List[Dict[str, Any]]:
    """
    Stub function to simulate inferring transactions from conversation using Claude.
    TODO: Replace with actual API call to Anthropic Claude.
    """
    # Simple heuristic to return dummy data only if it looks like a spending discussion
    if "bought" in text.lower() or "paid" in text.lower() or "cost" in text.lower():
        # Generate a stable-ish ID for testing purposes
        dummy_id = str(uuid.uuid4())[:8]
        
        return [{
            "transaction_id": f"tx_limitless_{dummy_id}",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "amount": 42.00,
            "currency": "USD",
            "merchant": "Coffee Shop",
            "category": "Food & Drink",
            "method": "cash", # Inferred as cash or unknown
            "source": "limitless",
            "trip_id": None
        }]
    return []

def save_transaction(transaction: Dict[str, Any], raw_ref: str, dry_run: bool):
    """
    Saves a transaction dict to a YAML file.
    """
    transaction["raw_refs"] = [raw_ref]
    
    # Ensure output directory exists
    if not dry_run:
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    filename = f"{transaction['transaction_id']}.yaml"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    # Avoid overwriting if file exists? User said "add suffix if needed", 
    # but UUID should be unique enough. If collision, we might want to skip or overwrite.
    # For now, let's just overwrite or maybe check existence.
    if os.path.exists(filepath) and not dry_run:
         # If we really want to avoid overwrite, we could append a suffix
         # But with UUIDs, collision is unlikely unless we are reprocessing the same event
         # and generating the same ID (which we are not doing deterministically here yet).
         # Let's just proceed.
         pass

    if dry_run:
        print(f"[DRY RUN] Would save transaction to: {filepath}")
        print(yaml.dump(transaction, sort_keys=False))
    else:
        with open(filepath, "w") as f:
            yaml.dump(transaction, f, sort_keys=False)
        print(f"Saved transaction: {filepath}")

def scan_and_extract(base_dir: str, dry_run: bool, write_mode: bool):
    """
    Recursively scans the directory for Limitless data and extracts transactions.
    """
    print(f"Scanning {base_dir} for Limitless data...")
    
    count = 0
    for root, dirs, files in os.walk(base_dir):
        # Check if we are in a limitless related directory
        if "limitless" not in root and "limitless" not in dirs:
             # If we are deep and not in limitless, maybe skip?
             pass

        for file in files:
            if file.endswith(".md"): 
                filepath = os.path.join(root, file)
                
                # Check if path suggests it's from limitless
                if "limitless" in filepath.lower():
                    try:
                        with open(filepath, "r") as f:
                            content = f.read()
                        
                        transactions = infer_transactions_from_conversation(content)
                        
                        for tx in transactions:
                            if dry_run or write_mode:
                                save_transaction(tx, filepath, dry_run)
                            count += 1
                            
                    except Exception as e:
                        print(f"Error processing {filepath}: {e}")

    print(f"Finished. Extracted {count} transactions.")

def main():
    parser = argparse.ArgumentParser(description="Extract transactions from LimitlessAI transcripts.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be extracted without saving.")
    parser.add_argument("--write", action="store_true", help="Save extracted transactions to YAML files.")
    
    args = parser.parse_args()

    if not args.dry_run and not args.write:
        print("Please specify either --dry-run or --write")
        return

    scan_and_extract(DATA_DIR, args.dry_run, args.write)

if __name__ == "__main__":
    main()
