


"""
Django Signals Implementation
Demonstrates synchronous, same-thread, and same-transaction behavior

Author: Almuspik R
Date: October 18, 2025
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
import time
import threading
from .models import SyncTestModel, ThreadTestModel, TransactionTestModel, AuditLog



# 1️ Synchronous signal test

@receiver(post_save, sender=SyncTestModel)
def sync_signal_handler(sender, instance, created, **kwargs):
    """
    Signal handler for testing synchronous execution.
    Introduces a deliberate delay to prove blocking behavior.
    """
    if created:
        print(f"[SIGNAL] Processing {instance.name}...")
        time.sleep(2)  # 2-second delay to prove synchronous behavior
        instance.processed = True
        instance.save(update_fields=['processed'])
        print(f"[SIGNAL] Completed processing {instance.name}")


 
# 2️ Same-thread signal test

@receiver(post_save, sender=ThreadTestModel)
def thread_signal_handler(sender, instance, created, **kwargs):
    """
    Signal handler for testing thread execution context.
    Captures and stores thread information.
    """
    if created:
        signal_thread_id = threading.current_thread().ident
        signal_thread_name = threading.current_thread().name
        instance.signal_thread_id = signal_thread_id
        instance.signal_thread_name = signal_thread_name
        instance.save(update_fields=['signal_thread_id', 'signal_thread_name'])

        print(f"[SIGNAL] Thread ID: {signal_thread_id}")
        print(f"[SIGNAL] Thread Name: {signal_thread_name}")


# 3️ Same-transaction signal test
@receiver(post_save, sender=TransactionTestModel)
def transaction_signal_handler(sender, instance, created, **kwargs):
    """
    Signal handler for testing transaction behavior.
    Creates an AuditLog entry that should be in the same transaction.
    """
    if created:
        AuditLog.objects.create(
            transaction_model=instance,
            action=f"Created: {instance.name}",
            details=f"Amount: {instance.amount}"
        )
        print(f"[SIGNAL] Audit log created for {instance.name}")
