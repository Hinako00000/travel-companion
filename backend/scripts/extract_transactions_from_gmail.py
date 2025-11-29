#!/usr/bin/env python3
"""
Script to extract spending transactions from normalized Gmail data.
Scans `data/memory/structured` for email content, uses a stubbed Claude API
to parse transactions, and saves them as YAML files.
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

def extract_transactions_with_claude(text: str) -> List[Dict[str, Any]]:
    """
    Stub function to simulate extracting transactions using Claude.
    TODO: Replace with actual API call to Anthropic Claude.
    """
    # Simple heuristic to return dummy data only if it looks like a receipt
    if "receipt" in text.lower() or "payment" in text.lower() or "order" in text.lower():
        # Generate a stable-ish ID for testing purposes based on content length or similar
        # In real world, we'd use the message ID or let Claude help generate a unique ID
        dummy_id = str(uuid.uuid4())[:8]
        
        return [{
            "transaction_id": f"tx_{dummy_id}",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "amount": 123.45,
            "currency": "USD",
            "merchant": "Example Merchant",
            "category": "Shopping",
            "method": "credit_card",
            "source": "gmail",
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

    if dry_run:
        print(f"[DRY RUN] Would save transaction to: {filepath}")
        print(yaml.dump(transaction, sort_keys=False))
    else:
        with open(filepath, "w") as f:
            yaml.dump(transaction, f, sort_keys=False)
        print(f"Saved transaction: {filepath}")

def scan_and_extract(base_dir: str, dry_run: bool, write_mode: bool):
    """
    Recursively scans the directory for Gmail data and extracts transactions.
    """
    print(f"Scanning {base_dir}...")
    
    count = 0
    for root, dirs, files in os.walk(base_dir):
        # Check if we are in a gmail related directory
        # Adjust this heuristic if the structure is strictly `structured/gmail/...`
        if "gmail" not in root and "gmail" not in dirs:
             # If we are at the top level, we might still want to go down
             # But if we are deep and not in gmail, maybe skip? 
             # For now, let's just look for files that might be emails or check path
             pass

        for file in files:
            if file.endswith(".md"): # Assuming normalized emails are markdown
                filepath = os.path.join(root, file)
                
                # Check if path suggests it's from gmail if strict checking is needed
                # For now, we'll process all MD files in 'gmail' directories
                if "/gmail/" in filepath or os.path.sep + "gmail" + os.path.sep in filepath:
                    try:
                        with open(filepath, "r") as f:
                            content = f.read()
                        
                        transactions = extract_transactions_with_claude(content)
                        
                        for tx in transactions:
                            if dry_run or write_mode:
                                save_transaction(tx, filepath, dry_run)
                            count += 1
                            
                    except Exception as e:
                        print(f"Error processing {filepath}: {e}")

    print(f"Finished. Extracted {count} transactions.")

def main():
    parser = argparse.ArgumentParser(description="Extract transactions from Gmail data.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be extracted without saving.")
    parser.add_argument("--write", action="store_true", help="Save extracted transactions to YAML files.")
    
    args = parser.parse_args()

    if not args.dry_run and not args.write:
        print("Please specify either --dry-run or --write")
        return

    scan_and_extract(DATA_DIR, args.dry_run, args.write)

if __name__ == "__main__":
    main()
