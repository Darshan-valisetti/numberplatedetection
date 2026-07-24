from django.db import models


class PlateRecord(models.Model):
    image = models.ImageField(upload_to='uploads/')
    plate_number = models.CharField(max_length=50, blank=True)
    confidence = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.plate_number or 'Pending'} ({self.confidence}%) - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

