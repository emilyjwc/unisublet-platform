from django.urls import path

from .views import (
    HomeView, CreateListingView, ListingDetailView, EditListingView,
    my_listings, apply_listing, send_message, submit_review, register, login_view, user_logout,
    profile, edit_profile, delete_listing, messages_list, reply_message,
    user_applications, listing_applications, update_application_status, view_application,
    activate, delete_message, mark_notification_as_read, message_detail, all_notifications,
    SavedListingsView, save_listing, unsave_listing, upload_verification, view_user_profile, search_listings,
    compare_prices
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('my-listings/', my_listings, name='my_listings'),
    path('listing/new/', CreateListingView.as_view(), name='create_listing'),
    path('listing/<int:pk>/', ListingDetailView.as_view(), name='listing_detail'),
    path('listing/<int:pk>/edit/', EditListingView.as_view(), name='edit_listing'),
    path('listing/<int:listing_id>/delete/', delete_listing, name='delete_listing'),
    path('listing/<int:listing_id>/apply/', apply_listing, name='apply_listing'),
    path('listing/<int:listing_id>/applications/', listing_applications, name='listing_applications'),
    path('listing/<int:listing_id>/message/', send_message, name='send_message'),
    path('listing/<int:listing_id>/review/', submit_review, name='submit_review'),

    path('applications/', user_applications, name='user_applications'),
    path('application/<int:application_id>/', view_application, name='view_application'),
    path('application/<int:application_id>/status/update/', update_application_status,
         name='update_application_status'),

    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', user_logout, name='logout'),
    path('activate/<uidb64>/<token>/', activate, name='activate'),

    path('profile/', profile, name='view_profile'),
    path('profile/edit/', edit_profile, name='edit_profile'),
    path('profile/verify/', upload_verification, name='upload_verification'),
    path('user/<str:username>/', view_user_profile, name='view_user_profile'),

    path('messages/', messages_list, name='messages_list'),
    path('messages/reply/<int:message_id>/', reply_message, name='reply_message'),
    path('messages/delete/<int:message_id>/', delete_message, name='delete_message'),
    path('notification/<int:notification_id>/read/', mark_notification_as_read, name='mark_notification_as_read'),
    path('notifications/', all_notifications, name='all_notifications'),
    path('message/<int:message_id>/', message_detail, name='message_detail'),
    path('saved/', SavedListingsView.as_view(), name='saved_listings'),
    path('listing/<int:listing_id>/save/', save_listing, name='save_listing'),
    path('listing/<int:listing_id>/unsave/', unsave_listing, name='unsave_listing'),
    path('listing/<int:listing_id>/compare-prices/', compare_prices, name='compare_prices'),
    path('search/', search_listings, name='search_listings'),
]
