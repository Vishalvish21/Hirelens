from django.db import models
from django.core.validators import MinValueValidator

# Registration for photographers
class Photographerreg(models.Model):
    # Profile Image
    photographerimage = models.ImageField(upload_to='photographerimages', blank=True, null=True)
    
    # Personal Information
    fullname = models.CharField(max_length=50)
    brandname = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=12, blank=True, null=True)
    password = models.CharField(max_length=50)
    confirmPassword = models.CharField(max_length=50)
    bio = models.TextField(blank=True, null=True)
    portfoliolink = models.URLField(max_length=200, blank=True, null=True)

    # Location Details
    location = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    zipcode = models.CharField(max_length=10, blank=True, null=True)
    service_areas = models.CharField(max_length=255, blank=True, null=True)

    # Professional Experience
    experience_years = models.CharField(max_length=10, blank=True, null=True)
    works_completed = models.IntegerField(default=0)
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    
    AVAILABILITY_CHOICES = [
        ('full-time', 'Full Time'),
        ('part-time', 'Part Time'),
        ('weekends', 'Weekends Only'),
        ('evenings', 'Evenings Only'),
        ('flexible', 'Flexible'),
    ]
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, blank=True, null=True)

    # Role
    ROLE_CHOICES = [
        ('professional', 'Professional Photographer'),
        ('enthusiast', 'Photography Enthusiast'),
        ('hobbyist', 'Hobbyist'),
        ('other', 'Other'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, blank=True, null=True)

    # Specialty
    SPECIALTY_CHOICES = [
        ('portrait', 'Portrait Photography'),
        ('wedding', 'Wedding Photography'),
        ('landscape', 'Landscape Photography'),
        ('wildlife', 'Wildlife Photography'),
        ('fashion', 'Fashion Photography'),
        ('sports', 'Sports Photography'),
        ('street', 'Street Photography'),
        ('other', 'Other'),
    ]
    specialty = models.CharField(max_length=50, choices=SPECIALTY_CHOICES, blank=True, null=True)

    # Experience Level
    EXPERIENCE_CHOICES = [
        ('beginner', 'Beginner (0-2 years)'),
        ('intermediate', 'Intermediate (2-5 years)'),
        ('advanced', 'Advanced (5-10 years)'),
        ('expert', 'Expert (10+ years)'),
    ]
    experience = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, blank=True, null=True)

    # Camera Equipment (stored as comma-separated string)
    camera = models.CharField(max_length=255, blank=True, null=True)

    # Software Skills (stored as comma-separated string)
    skills = models.CharField(max_length=255, blank=True, null=True)

    # Membership
    MEMBERSHIP_CHOICES = [
        ('free', 'Free Membership'),
        ('pro', 'Pro Membership'),
        ('premium', 'Premium Membership'),
    ]
    membership = models.CharField(max_length=10, choices=MEMBERSHIP_CHOICES, default='free')

    # Terms & newsletter
    agreed_terms = models.BooleanField(default=False)
    subscribed_newsletter = models.BooleanField(default=False)

    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.fullname} ({self.email})"

    def get_camera_list(self):
        """Return camera equipment as list"""
        return self.camera.split(',') if self.camera else []

    def get_skills_list(self):
        """Return software skills as list"""
        return self.skills.split(',') if self.skills else []
    
    def get_total_bookings(self):
        """Get total bookings for this photographer"""
        try:
            from user_app.models import Booking
            return Booking.objects.filter(photographer=self).count()
        except:
            return 0
    
    def get_pending_bookings(self):
        """Get pending bookings for this photographer"""
        try:
            from user_app.models import Booking
            return Booking.objects.filter(photographer=self, status='pending').count()
        except:
            return 0

class GalleryImage(models.Model):
    CATEGORY_CHOICES = [
        ('wedding', 'Wedding'),
        ('corporate', 'Corporate'),
        ('portrait', 'Portrait'),
        ('event', 'Special Event'),
        ('landscape', 'Landscape'),
        ('fashion', 'Fashion'),
        ('sports', 'Sports'),
    ]
    
    photographer = models.ForeignKey(Photographerreg, on_delete=models.CASCADE, related_name='gallery_images')
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='gallery_images/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    is_premium = models.BooleanField(default=False)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.title} - {self.photographer.fullname}"
    
    def get_category_display(self):
        return dict(self.CATEGORY_CHOICES).get(self.category, self.category)