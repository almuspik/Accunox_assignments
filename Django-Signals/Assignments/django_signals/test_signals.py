"""
Django Signals Testing Script
Demonstrates:
1. Synchronous signal behavior
2. Same-thread signal behavior
3. Same-transaction signal behavior
Author: Almuspik R
Date: October 2025
"""

import os
import sys
import django
import threading
import time

# Setup Django environment
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Assignments.settings")
django.setup()


# Import models AFTER setup

from django_signals.models import SyncTestModel, ThreadTestModel, TransactionTestModel


# Helper functions
def test_sync_signal():
    print("\n=== Testing Sync Signal ===")
    start = time.time()
    sync_obj = SyncTestModel.objects.create(name="Sync Demo")
    print(f"[MAIN] Sync object created: {sync_obj.name}")
    end = time.time()
    print(f"[INFO] Total time taken: {end - start:.2f}s (shows blocking if > 2s)")

def test_thread_signal():
    print("\n=== Testing Thread Signal ===")
    main_thread_id = threading.get_ident()
    print(f"[MAIN] Main thread ID: {main_thread_id}")

    thread_obj = ThreadTestModel.objects.create(
        name="Thread Demo",
        caller_thread_id=main_thread_id,
        caller_thread_name=threading.current_thread().name,
    )

    print(f"[MAIN] Thread object created: {thread_obj.name}")
    print(f"[MAIN] Signal thread ID stored: {thread_obj.signal_thread_id}")
    print(f"[MAIN] Signal thread Name stored: {thread_obj.signal_thread_name}")

    if thread_obj.caller_thread_id == thread_obj.signal_thread_id:
        print(" Same thread confirmed!")
    else:
        print(" Signal executed in different thread.")

def test_transaction_signal():
    print("\n=== Testing Transaction Signal ===")
    tx_obj = TransactionTestModel.objects.create(name="Transaction Demo", amount=100)
    print(f"[MAIN] Transaction object created: {tx_obj.name}")

    # check if AuditLog exists
    audit_logs = tx_obj.audit_logs.all()
    if audit_logs.exists():
        print(f"✅ {audit_logs.count()} AuditLog(s) created in same transaction.")
    else:
        print(" No AuditLog found — possible transaction rollback or signal issue.")

# -----------------------------
# Command line entry point
# -----------------------------
if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Usage:")
        print("  python test_signals.py sync        # Test synchronous signal")
        print("  python test_signals.py thread      # Test same-thread behavior")
        print("  python test_signals.py tx          # Test same-transaction behavior")
        print("  python test_signals.py all         # Run all tests sequentially")
        sys.exit(0)

    command = sys.argv[1].lower()

    if command in ("sync", "all"):
        test_sync_signal()

    if command in ("thread", "all"):
        test_thread_signal()

    if command in ("tx", "all"):
        test_transaction_signal()

    print("\n✅ All requested signal tests completed successfully.")
