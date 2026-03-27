from django.contrib import admin

from .models import UserProfile, Listing, Application, Message, Review, SavedListing, ProfileVerification

# Automatically register basic models to prevent duplicate registration errors
model_list = [UserProfile, Listing, Application, Message, Review]
for model in model_list:
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass


# 🔧 Admin Customization for SavedListing
@admin.register(SavedListing)
class SavedListingAdmin(admin.ModelAdmin):
    list_display = ('user', 'listing', 'saved_at')  # Displayed columns in admin list view
    search_fields = ('user__username', 'listing__title')  # Enable keyword search
    list_filter = ('saved_at',)  # Enable filtering by date


@admin.register(ProfileVerification)
class ProfileVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_verified', 'requested_at')
    list_filter = ('is_verified',)
    search_fields = ('user__username',)
