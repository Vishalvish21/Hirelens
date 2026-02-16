from django.db import models
from photographers.models import Photographerreg
from django.contrib.auth.models import User


#user_registration
class Userreg(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    userimage = models.ImageField(upload_to='user_images/', blank=True, null=True)
    password = models.CharField(max_length=100)
    confirmPassword = models.CharField(max_length=100)

    def __str__(self):
        return self.name

#bookings
class Booking(models.Model):
    EVENT_CHOICES = [
        ('Wedding', 'Wedding'),
        ('Pre-wedding', 'Pre-wedding'),
        ('Portraits', 'Portraits'),
        ('Product/Shoot', 'Product/Shoot'),
        ('Event/Concert', 'Event/Concert'),
        ('Corporate', 'Corporate'),
        ('Other', 'Other'),
    ]

    PACKAGE_CHOICES = [
        ('Basic', 'Basic'),
        ('Standard', 'Standard'),
        ('Premium', 'Premium'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(Userreg, on_delete=models.CASCADE, null=True, blank=True)
    photographer = models.ForeignKey('photographers.Photographerreg', on_delete=models.CASCADE, related_name='bookings', null=True, blank=True)    
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    event_type = models.CharField(max_length=50, choices=EVENT_CHOICES)
    date = models.DateField()
    time = models.TimeField(blank=True, null=True)
    location = models.CharField(max_length=255)
    hours = models.PositiveIntegerField(blank=True, null=True)
    preferences = models.TextField(blank=True, null=True)
    package = models.CharField(max_length=20, choices=PACKAGE_CHOICES, default='Basic')
    budget = models.PositiveIntegerField(blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} - {self.event_type} ({self.date})"
    
#reviews
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username}"

class RatingReview(models.Model):
    photographer = models.ForeignKey(
        Photographerreg,
        on_delete=models.CASCADE,
        related_name='reviews',
        null=True,  # allow null temporarily
        blank=True
    )
    name = models.CharField(max_length=100)
    ratings = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    reviews = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.ratings}★)"

# class RatingReview(models.Model):
#     photographer = models.ForeignKey(Photographerreg, on_delete=models.CASCADE)
#     name = models.CharField(max_length=100)
#     ratings = models.IntegerField()
#     reviews = models.TextField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.name} - {self.ratings} Stars"
# following system
# In user_app/models.py - Add these models if not present

class PhotographerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    photographer = models.OneToOneField('photographers.Photographerreg', on_delete=models.CASCADE, null=True, blank=True)
    profile_image = models.ImageField(upload_to='photographer_profiles/', default='default.jpg')
    bio = models.TextField(blank=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.user.username} Profile"

class Follow(models.Model):
    follower = models.ForeignKey(User, related_name='following_set', on_delete=models.CASCADE)
    following_photographer = models.ForeignKey(PhotographerProfile, related_name='followers_set', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following_photographer')

    def __str__(self):
        return f"{self.follower.username} follows {self.following_photographer.user.username}"

class Post(models.Model):
    photographer = models.ForeignKey(PhotographerProfile, on_delete=models.CASCADE, related_name='posts')
    image = models.ImageField(upload_to='posts/')
    caption = models.TextField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def total_likes(self):
        return self.likes.count()

    def total_comments(self):
        return self.comments.count()

    def __str__(self):
        return f"Post by {self.photographer.user.username}"

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name='likes', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.username} likes {self.post.id}"

class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, related_name='comments', on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username}: {self.text[:20]}..."