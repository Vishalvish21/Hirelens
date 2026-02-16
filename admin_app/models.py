from django.db import models

# Create your models here.
from django.db import models

# Create your models here.

class Profiles(models.Model):
    brand_name = models.CharField(max_length=30)
    name = models.CharField(max_length=30)
    skills = models.CharField(max_length=255)
    experience = models.CharField(max_length=10, default='0-1')  # Add this field
    is_verified = models.BooleanField(default=False)  # Add this field
    device_name = models.CharField(max_length=255)
    device_count = models.IntegerField()
    location = models.CharField(max_length=255)
    about = models.TextField()
    portfolio = models.URLField(blank=True, null=True)
    profile_image = models.ImageField(upload_to="images")
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)

    def __str__(self):
        return self.name
    
class CommunityGallery(models.Model):
    CATEGORY_CHOICES = [
        ('portrait', 'Portrait'),
        ('landscape', 'Landscape'),
        ('wedding', 'Wedding'),
        ('fashion', 'Fashion'),
        ('travel', 'Travel'),
        ('corporate', 'Corporate'),
        ('event', 'Special Events'),
    ]
    
    LAYOUT_CHOICES = [
        ('square', 'Square'),
        ('portrait', 'Portrait'),
        ('landscape', 'Landscape'),
        ('wide', 'Wide'),
        ('tall', 'Tall'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='community_gallery/')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    layout_class = models.CharField(max_length=20, choices=LAYOUT_CHOICES)
    photographer_name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title