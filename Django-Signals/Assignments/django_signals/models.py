"""
Models for Django Signals Testing
Each model is designed to test specific signal behavior

Author: [Your Name]
"""

from django.db import models


class SyncTestModel(models.Model):
    """
    Model for testing synchronous signal execution (Question 1)
    
    When this model is saved, the signal handler will introduce a delay.
    If signals are synchronous, the save operation will be blocked.
    """
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Sync Test Model"
        verbose_name_plural = "Sync Test Models"
    
    def __str__(self):
        return f"SyncTest: {self.name}"


class ThreadTestModel(models.Model):
    """
    Model for testing thread execution context (Question 2)
    
    The signal handler will capture thread information and store it here
    for comparison with the caller's thread.
    """
    name = models.CharField(max_length=100)
    caller_thread_id = models.BigIntegerField(null=True, blank=True)
    caller_thread_name = models.CharField(max_length=100, null=True, blank=True)
    signal_thread_id = models.BigIntegerField(null=True, blank=True)
    signal_thread_name = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Thread Test Model"
        verbose_name_plural = "Thread Test Models"
    
    def __str__(self):
        return f"ThreadTest: {self.name}"
    
    def threads_match(self):
        """Helper method to check if threads match"""
        return (self.caller_thread_id == self.signal_thread_id and
                self.caller_thread_name == self.signal_thread_name)


class TransactionTestModel(models.Model):
    """
    Model for testing transaction behavior (Question 3)
    
    When saved, triggers a signal that creates an AuditLog.
    Both should be in the same transaction.
    """
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Transaction Test Model"
        verbose_name_plural = "Transaction Test Models"
    
    def __str__(self):
        return f"TransactionTest: {self.name} (${self.amount})"


class AuditLog(models.Model):
    """
    Audit log created by signal handler
    
    This model is created in the signal handler for TransactionTestModel.
    If transaction is rolled back, this should also be rolled back.
    """
    transaction_model = models.ForeignKey(
        TransactionTestModel,
        on_delete=models.CASCADE,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Audit: {self.action} at {self.timestamp}"