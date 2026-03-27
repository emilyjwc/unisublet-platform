from django.contrib.auth.models import User
from django.db import models
from django.templatetags.static import static
from django.utils.timezone import now


# User Profile
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)
    university = models.CharField(max_length=255, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    contact_info = models.CharField(max_length=255, blank=True, null=True)

    def get_profile_picture(self):
        if self.profile_picture:
            return self.profile_picture.url
        return static('profiles/profile_default.png')

    def __str__(self):
        return self.user.username


class LeaseDuration(models.Model):
    name = models.CharField(max_length=100)  # 例如："短期"、"長期"
    min_months = models.IntegerField(help_text="Minimum lease duration in months")
    max_months = models.IntegerField(help_text="Maximum lease duration in months")

    def __str__(self):
        return self.name


# Main listing model for sublease postings
class Listing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.CharField(max_length=255, blank=True, null=True)
    available_from = models.DateField()
    available_until = models.DateField()
    posted_on = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    # subleasing day count
    lease_duration_min_days = models.IntegerField(default=30, help_text="Minimum lease duration in days")

    def __str__(self):
        return f"{self.title} - ${self.price}"

    class Meta:
        ordering = ["-posted_on"]


# Listing image model to support multiple images per listing
class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to="listings/")

    def __str__(self):
        return f"Image for {self.listing.title}"


# Application model for users applying to listings
class Application(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Accepted", "Accepted"),
        ("Rejected", "Rejected"),
        ("Withdrawn", "Withdrawn"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    message = models.TextField(blank=True, null=True)
    applied_on = models.DateTimeField(default=now, editable=False)

    # date is a must fill
    preferred_start_date = models.DateField(default=now)
    preferred_end_date = models.DateField(default=now)

    def __str__(self):
        return f"Application by {self.user.username} for {self.listing.title} - {self.status}"

    class Meta:
        ordering = ["-applied_on"]
        unique_together = ('user', 'listing')  # optional: prevent duplicate applications


# Messaging system model
class Message(models.Model):
    sender = models.ForeignKey(User, related_name="sent_messages", on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name="received_messages", on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, blank=True, null=True)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='replies')
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Message from {self.sender.username} to {self.receiver.username}"

    def save(self, *args, **kwargs):
        if self._state.adding and self.sender == self.receiver:
            raise ValueError("Users cannot send messages to themselves.")
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-timestamp"]


# Review model for listings
class Review(models.Model):
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True, null=True)
    date = models.DateField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.listing.title} - {self.rating} Stars"

    def save(self, *args, **kwargs):
        if self.reviewer == self.listing.user:
            raise ValueError("Users cannot review their own listings.")
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-date"]


# listings/models.py
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=255)
    url = models.URLField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    shown = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.message}"


class SavedListing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'listing')


class ProfileVerification(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_verified = models.BooleanField(default=False)
    uploaded_id = models.ImageField(upload_to='verifications/', null=True, blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Verified: {self.is_verified}"
