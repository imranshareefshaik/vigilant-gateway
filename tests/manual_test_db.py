import sys
import os
import sqlite3

# This line allows Python to find the 'core' folder from inside the 'tests' folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import init_db, save_transaction, update_transaction_status

print("🚀 Starting Phase 1 Verification Test...")

# 1. Initialize Database
print("Initializing database file...")
init_db()

# 2. Save a Dummy Financial Request
print("Simulating a payment transaction ingestion...")
sample_payload = {"amount": 500, "currency": "INR", "user_id": "cust_99"}
save_transaction(
    tx_id="tx_2026_001",
    url="https://api.stripe.com/v1/charges",
    payload_dict=sample_payload
)

# 3. Check if it exists in the database file
print("Querying the database to verify entry...")
with sqlite3.connect("gateway_state.db") as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT id, status, payload FROM transactions WHERE id = 'tx_2026_001'")
    row = cursor.fetchone()

if row and row[1] == 'QUEUED':
    print(f"✅ Success! Data recorded correctly: ID={row[0]}, Status={row[1]}")
    
    # 4. Test Status Update Function
    print("Testing status update to 'PROCESSING'...")
    update_transaction_status("tx_2026_001", "PROCESSING")
    
    cursor.execute("SELECT status FROM transactions WHERE id = 'tx_2026_001'")
    updated_status = cursor.fetchone()[0]
    
    if updated_status == "PROCESSING":
        print("✅ Success! Status update verified.")
        print("\n🎉 PHASE 1 DATABASE ENGINE PASSES ALL TESTS!")
    else:
        print("❌ Status update failed.")
else:
    print("❌ Data entry verification failed.")