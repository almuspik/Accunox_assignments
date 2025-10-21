"""
Management command to demonstrate all signal behaviors
Run: python manage.py demo_signals

Author: [Your Name]
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from signals_demo.models import (
    SyncTestModel, ThreadTestModel, TransactionTestModel, AuditLog
)
import threading
import time
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)


class Command(BaseCommand):
    help = 'Demonstrates Django Signals behavior (synchronous, threading, transactions)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--test',
            type=str,
            choices=['sync', 'thread', 'transaction', 'all'],
            default='all',
            help='Which test to run'
        )

    def handle(self, *args, **options):
        test_type = options['test']
        
        self.stdout.write(Fore.CYAN + "=" * 80)
        self.stdout.write(Fore.CYAN + "DJANGO SIGNALS DEMONSTRATION")
        self.stdout.write(Fore.CYAN + "=" * 80 + "\n")
        
        if test_type in ['sync', 'all']:
            self.test_synchronous()
        
        if test_type in ['thread', 'all']:
            self.test_threading()
        
        if test_type in ['transaction', 'all']:
            self.test_transaction()
        
        self.stdout.write(Fore.GREEN + "\n✓ All demonstrations completed!\n")

    def test_synchronous(self):
        """Demonstrate Question 1: Synchronous execution"""
        self.stdout.write(Fore.YELLOW + "\n" + "=" * 80)
        self.stdout.write(Fore.YELLOW + "TEST 1: SYNCHRONOUS EXECUTION")
        self.stdout.write(Fore.YELLOW + "Question: Are Django signals synchronous or asynchronous?")
        self.stdout.write(Fore.YELLOW + "=" * 80 + "\n")
        
        self.stdout.write("Creating model instance (signal has 2-second delay)...\n")
        
        start_time = time.time()
        obj = SyncTestModel.objects.create(name="Sync Test Object")
        end_time = time.time()
        
        execution_time = end_time - start_time
        
        self.stdout.write(f"\n{Fore.CYAN}Results:")
        self.stdout.write(f"  Object created: {obj.name}")
        self.stdout.write(f"  Total execution time: {execution_time:.2f} seconds")
        
        if execution_time >= 2.0:
            self.stdout.write(Fore.GREEN + "\n✓ PROOF: Execution was BLOCKED by signal (took ~2 seconds)")
            self.stdout.write(Fore.GREEN + "✓ CONCLUSION: Django signals are SYNCHRONOUS\n")
        else:
            self.stdout.write(Fore.RED + "\n✗ Unexpected: Signal did not block execution\n")

    def test_threading(self):
        """Demonstrate Question 2: Same thread execution"""
        self.stdout.write(Fore.YELLOW + "\n" + "=" * 80)
        self.stdout.write(Fore.YELLOW + "TEST 2: THREAD EXECUTION")
        self.stdout.write(Fore.YELLOW + "Question: Do signals run in the same thread as the caller?")
        self.stdout.write(Fore.YELLOW + "=" * 80 + "\n")
        
        # Get caller's thread info
        caller_thread_id = threading.current_thread().ident
        caller_thread_name = threading.current_thread().name
        
        self.stdout.write(f"Caller thread ID: {caller_thread_id}")
        self.stdout.write(f"Caller thread name: {caller_thread_name}\n")
        
        # Create object (signal will capture its thread info)
        obj = ThreadTestModel.objects.create(
            name="Thread Test Object",
            caller_thread_id=caller_thread_id,
            caller_thread_name=caller_thread_name
        )
        
        # Refresh to get signal's updates
        obj.refresh_from_db()
        
        self.stdout.write(f"\n{Fore.CYAN}Results:")
        self.stdout.write(f"  Caller Thread ID:  {obj.caller_thread_id}")
        self.stdout.write(f"  Signal Thread ID:  {obj.signal_thread_id}")
        self.stdout.write(f"  Caller Thread Name: {obj.caller_thread_name}")
        self.stdout.write(f"  Signal Thread Name: {obj.signal_thread_name}")
        
        if obj.threads_match():
            self.stdout.write(Fore.GREEN + "\n✓ PROOF: Thread IDs and names MATCH")
            self.stdout.write(Fore.GREEN + "✓ CONCLUSION: Signals run in the SAME THREAD as caller\n")
        else:
            self.stdout.write(Fore.RED + "\n✗ Thread IDs don't match (unexpected)\n")

    def test_transaction(self):
        """Demonstrate Question 3: Same transaction behavior"""
        self.stdout.write(Fore.YELLOW + "\n" + "=" * 80)
        self.stdout.write(Fore.YELLOW + "TEST 3: TRANSACTION BEHAVIOR")
        self.stdout.write(Fore.YELLOW + "Question: Do signals run in the same database transaction?")
        self.stdout.write(Fore.YELLOW + "=" * 80 + "\n")
        
        # Test 3a: Rollback scenario
        self.stdout.write(Fore.CYAN + "\nTest 3a: Transaction Rollback Scenario")
        self.stdout.write("-" * 80 + "\n")
        
        initial_count = TransactionTestModel.objects.count()
        initial_audit_count = AuditLog.objects.count()
        
        self.stdout.write(f"Before transaction:")
        self.stdout.write(f"  TransactionTestModel count: {initial_count}")
        self.stdout.write(f"  AuditLog count: {initial_audit_count}\n")
        
        try:
            with transaction.atomic():
                obj = TransactionTestModel.objects.create(
                    name="Rollback Test",
                    amount=1000.00
                )
                self.stdout.write(f"Created object: {obj.name}")
                
                # Check counts inside transaction
                temp_count = TransactionTestModel.objects.count()
                temp_audit = AuditLog.objects.count()
                self.stdout.write(f"  Inside transaction - Models: {temp_count}, Audits: {temp_audit}")
                
                # Force rollback
                raise Exception("Forcing rollback!")
                
        except Exception as e:
            self.stdout.write(f"\nException raised: {e}")
        
        final_count = TransactionTestModel.objects.count()
        final_audit_count = AuditLog.objects.count()
        
        self.stdout.write(f"\nAfter rollback:")
        self.stdout.write(f"  TransactionTestModel count: {final_count}")
        self.stdout.write(f"  AuditLog count: {final_audit_count}")
        
        if final_count == initial_count and final_audit_count == initial_audit_count:
            self.stdout.write(Fore.GREEN + "\n✓ PROOF: Both model and audit log were ROLLED BACK")
            self.stdout.write(Fore.GREEN + "✓ CONCLUSION: Signals run in the SAME TRANSACTION\n")
        else:
            self.stdout.write(Fore.RED + "\n✗ Counts don't match (unexpected)\n")
        
        # Test 3b: Successful commit
        self.stdout.write(Fore.CYAN + "\nTest 3b: Successful Transaction Commit")
        self.stdout.write("-" * 80 + "\n")
        
        with transaction.atomic():
            obj = TransactionTestModel.objects.create(
                name="Success Test",
                amount=2000.00
            )
            self.stdout.write(f"Created and committed: {obj.name}")
        
        commit_count = TransactionTestModel.objects.count()
        commit_audit = AuditLog.objects.count()
        
        self.stdout.write(f"\nAfter successful commit:")
        self.stdout.write(f"  TransactionTestModel count: {commit_count}")
        self.stdout.write(f"  AuditLog count: {commit_audit}")
        self.stdout.write(Fore.GREEN + "✓ Both persisted together in same transaction\n")