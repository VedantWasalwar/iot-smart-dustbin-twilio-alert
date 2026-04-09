from django.db import models


class WasteData(models.Model):
    STATUS_FULL = "FULL"
    STATUS_EMPTY = "EMPTY"

    STATUS_CHOICES = [
        (STATUS_FULL, "FULL"),
        (STATUS_EMPTY, "EMPTY"),
    ]

    distance = models.FloatField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.status} ({self.distance:.1f} cm) @ {self.timestamp}"


class AlertLog(models.Model):
    """
    Stores when we actually sent an email alert, so the UI can show "Last Alert Sent"
    and we can avoid duplicates beyond the EMPTY→FULL status-change rule.
    """

    waste_data = models.ForeignKey(WasteData, on_delete=models.CASCADE, related_name="alerts")
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Alert sent @ {self.sent_at}"

