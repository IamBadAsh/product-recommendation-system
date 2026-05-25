from django.db import models
from django.contrib.auth.models import User

class DBConnection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    host = models.CharField(max_length=255)
    port = models.IntegerField()
    database = models.CharField(max_length=255)
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    in_use = models.BooleanField(default=False)

    selected_view = models.CharField(max_length=255, null=True, blank=True)

    # ✅ ADD THIS (fixes your crash)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.database}"