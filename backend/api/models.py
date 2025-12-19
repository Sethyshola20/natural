from django.db import models
from django.contrib.auth.models import User

class Pitch(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    
    # Sensor data
    moisture = models.FloatField(default=50.0) # 0-100
    nutrients = models.FloatField(default=50.0) # 0-100
    soil_density = models.FloatField(default=50.0) # 0-100
    
    grass_health_index = models.IntegerField(default=100)
    last_maintenance = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_ghi(self):
        """Calculates GHI based on moisture (40%), nutrients (40%), and density (20%)."""
        ghi = (self.moisture * 0.4) + (self.nutrients * 0.4) + (self.soil_density * 0.2)
        self.grass_health_index = int(ghi)
        self.save()

    def __str__(self):
        return self.name

class MaintenanceEntry(models.Model):
    CATEGORIES = [
        ('LABOR', 'Main d\'œuvre'),
        ('WATER', 'Arrosage'),
        ('FERTILIZER', 'Engrais'),
        ('REPAIR', 'Réparation'),
        ('OTHER', 'Autre'),
    ]
    pitch = models.ForeignKey(Pitch, on_delete=models.CASCADE, related_name='maintenance_logs')
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    category = models.CharField(max_length=20, choices=CATEGORIES, default='OTHER')
    type = models.CharField(max_length=50) # Tonte, Arrosage, Engrais, etc.
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_category_display()} - {self.pitch.name}"
