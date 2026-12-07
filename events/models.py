from django.db import models

class Comment(models.Model):
    event_id = models.CharField(max_length=100)
    event_name = models.CharField(max_length=255)
    text = models.TextField()
    owner_session = models.CharField(max_length=40, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.event_name
