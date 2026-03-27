from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.views.generic import ListView, CreateView, UpdateView, DetailView

from .forms import ListingForm, ApplicationForm, MessageForm, ReviewForm, UserProfileForm, CustomUserCreationForm
from .models import Listing, Application, Message, UserProfile, ListingImage, Notification, SavedListing, \
    ProfileVerification
from .tokens import account_activation_token


# Home page
class HomeView(ListView):
    model = Listing
    template_name = 'home.html'
    context_object_name = 'listings'

    def get_queryset(self):
        return Listing.objects.filter(is_active=True).order_by('-posted_on')


# View listings created by the current logged-in user
@login_required
def my_listings(request):
    listings = Listing.objects.filter(user=request.user, is_active=True).order_by('-posted_on')
    return render(request, 'my_listings.html', {'listings': listings})


# Create a new listing
class CreateListingView(LoginRequiredMixin, CreateView):
    model = Listing
    form_class = ListingForm
    template_name = 'create_listing.html'
    success_url = reverse_lazy('my_listings')

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)

        # Save images (still need to override if multiple upload used)
        for img in self.request.FILES.getlist('images'):
            ListingImage.objects.create(listing=self.object, image=img)

        messages.success(self.request, "Listing created successfully!")
        return response


# Edit an existing listing
class EditListingView(LoginRequiredMixin, UpdateView):
    model = Listing
    form_class = ListingForm
    template_name = 'edit_listing.html'
    context_object_name = 'listing'

    def get_queryset(self):
        # users can only edit their own listing
        return Listing.objects.filter(user=self.request.user)

    def form_valid(self, form):
        listing = form.save(commit=False)
        listing.user = self.request.user
        listing.save()

        if 'images' in self.request.FILES:
            for image in self.request.FILES.getlist('images'):
                listing.images.create(image=image)

        messages.success(self.request, "Listing updated successfully!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('my_listings')


# View listing details and messages
class ListingDetailView(DetailView):
    model = Listing
    template_name = 'listing_detail.html'
    context_object_name = 'listing'

    def get_queryset(self):
        return Listing.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        listing = self.get_object()
        context['messages_list'] = Message.objects.filter(listing=listing, parent=None).order_by('-timestamp')
        context['applications'] = Application.objects.filter(
            listing=listing) if self.request.user == listing.user else None
        context['is_saved'] = SavedListing.objects.filter(user=self.request.user,
                                                          listing=listing).exists() if self.request.user.is_authenticated else False
        return context


# Apply to a listing
@login_required
def apply_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.listing = listing
            application.save()
            messages.success(request, "Application submitted successfully!")
            return redirect('user_applications')
        else:
            print("Form errors:", form.errors)
    else:
        form = ApplicationForm()

    return render(request, 'apply_listing.html', {'form': form, 'listing': listing})


# View applications submitted by the current user
@login_required
def user_applications(request):
    applications = Application.objects.filter(user=request.user).order_by('-applied_on')
    return render(request, 'user_applications.html', {'applications': applications})


# View applications for a specific listing (listing owner only)
@login_required
def listing_applications(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, user=request.user)
    applications = Application.objects.filter(listing=listing).order_by('-applied_on')
    return render(request, 'listing_applications.html', {'listing': listing, 'applications': applications})


# View a single application (applicant or listing owner)
@login_required
def view_application(request, application_id):
    application = get_object_or_404(Application, id=application_id)
    if application.user != request.user and application.listing.user != request.user:
        messages.error(request, "You are not authorized to view this application.")
        return redirect('home')
    return render(request, 'view_application.html', {'application': application})


# Update the status of an application
@login_required
def update_application_status(request, application_id):
    application = get_object_or_404(Application, id=application_id, listing__user=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application.STATUS_CHOICES):
            application.status = new_status
            application.save()

            # notifications
            Notification.objects.create(
                user=application.user,
                message=f"Your application for '{application.listing.title}' was {application.status.lower()}",
                url=reverse('messages_list')
            )

            messages.success(request, f"Application status updated to {new_status}.")
        else:
            messages.error(request, "Invalid status update.")
    return redirect('listing_applications', listing_id=application.listing.id)


# Send a message to the listing owner
@login_required
def send_message(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    if request.user == listing.user:
        messages.error(request, "You cannot message yourself.")
        return redirect('listing_detail', listing_id=listing.id)

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.sender = request.user
            message.receiver = listing.user
            message.listing = listing
            message.save()

            Notification.objects.create(
                user=message.receiver,
                message=f"Message from {message.sender.username}",
                url=reverse('message_detail', args=[message.id])
            )

            messages.success(request, "Message sent successfully!")
            return redirect(reverse('messages_list') + '?sent=1')

    else:
        form = MessageForm()
    return render(request, 'send_message.html', {'form': form, 'listing': listing})


# messages_list
@login_required
def messages_list(request):
    user = request.user

    received_messages = Message.objects.filter(receiver=user).order_by('-timestamp')
    sent_messages = Message.objects.filter(sender=user).order_by('-timestamp')

    # set the unread messages to read
    Message.objects.filter(receiver=user, is_read=False).update(is_read=True)
    Notification.objects.filter(user=user, is_read=False, url__contains='/message/').update(is_read=True)

    return render(request, 'messages_list.html', {
        'received_messages': received_messages,
        'sent_messages': sent_messages
    })


@login_required
def message_detail(request, message_id):
    message = get_object_or_404(Message, id=message_id)

    if request.user != message.receiver and request.user != message.sender:
        messages.error(request, "You do not have permission to view this message.")
        return redirect('home')

    if not message.is_read and request.user == message.receiver:
        message.is_read = True
        message.save()

        Notification.objects.filter(user=request.user, url=reverse('message_detail', args=[message_id])).update(
            is_read=True)

    return render(request, 'message_detail.html', {'message': message})


@login_required
def view_message(request, message_id):
    message = get_object_or_404(Message, id=message_id, receiver=request.user)

    if not message.is_read:
        message.is_read = True
        message.save()

    return render(request, 'message_detail.html', {'message': message})


# Reply to a message
@login_required
def reply_message(request, message_id):
    parent_message = get_object_or_404(Message, id=message_id)
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.sender = request.user
            reply.receiver = parent_message.sender
            reply.listing = parent_message.listing
            reply.parent = parent_message
            reply.save()

            # Create notification for the receiver
            Notification.objects.create(
                user=reply.receiver,
                message=f"Message from {reply.sender.username}",
                url=reverse('message_detail', args=[reply.id])
            )

            # Success message
            messages.success(request, "Reply sent successfully!")

            return redirect(reverse('messages_list'))

    else:
        form = MessageForm()

    return render(request, 'reply_message.html', {'form': form, 'parent_message': parent_message})


# Delete message
@login_required
def delete_message(request, message_id):
    message = get_object_or_404(Message, id=message_id)

    # sender or receiver only
    if request.user != message.receiver and request.user != message.sender:
        messages.error(request, "You do not have permission to delete this message.")

    if request.method == "POST":
        # Delete related notification if it exists
        Notification.objects.filter(url=reverse('message_detail', args=[message.id])).delete()

        message.delete()
        messages.success(request, "Message deleted successfully.")
        return redirect('/messages/?deleted=1')

    return render(request, 'delete_message.html', {'message': message})


# Submit a review for a listing
@login_required
def submit_review(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    if request.user == listing.user:
        messages.error(request, "You cannot review your own listing.")
        return redirect('listing_detail', listing_id=listing.id)
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.listing = listing
            review.save()
            messages.success(request, "Review submitted successfully!")
            return redirect('listing_detail', pk=listing.id)
    else:
        form = ReviewForm()
    return render(request, 'submit_review.html', {'form': form, 'listing': listing})


# Deactivate a listing
@login_required
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, user=request.user)
    if request.method == 'POST':
        listing.is_active = False
        listing.save()
        messages.success(request, "Listing has been deactivated.")
        return redirect('my_listings')
    return render(request, 'delete_listing.html', {'listing': listing})


# View the profile of the current user
@login_required
def profile(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    profile_picture = user_profile.get_profile_picture()
    return render(request, 'profile.html', {'user_profile': user_profile, 'profile_picture': profile_picture})


# Edit the current user's profile
@login_required
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('view_profile')
    else:
        form = UserProfileForm(instance=profile, user=request.user)
    return render(request, 'edit_profile.html', {'form': form})


def view_user_profile(request, username):
    user = get_object_or_404(User, username=username)
    user_profile = user.userprofile
    return render(request, 'user_profile_public.html', {'user_profile': user_profile})


# Register a new user with email verification
def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Require email activation
            user.save()
            UserProfile.objects.create(user=user)

            current_site = get_current_site(request)
            subject = 'Activate Your Account'
            message = render_to_string('activation_email.html', {
                'user': user,
                'domain': current_site.domain,
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': account_activation_token.make_token(user),
            })
            send_mail(subject, message, 'admin@example.com', [user.email])
            messages.success(request, 'Please check your email to activate your account.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})


# Handle user login
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Login successful!")
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# User logout
def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect('login')


# Activate account through email link
def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        messages.success(request, 'Your account has been activated!')
        return render(request, 'activation_success.html')
    else:
        return render(request, 'activation_invalid.html')


@login_required
def all_notifications(request):
    notifications = request.user.notifications.all()
    notifications.update(is_read=True)
    return render(request, 'notifications_list.html', {'notifications': notifications})


@login_required
def mark_notification_as_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    if notification.url:
        return redirect(notification.url)
    return redirect('home')


@login_required
def save_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    saved, created = SavedListing.objects.get_or_create(user=request.user, listing=listing)
    print("✅ Saved:", created)
    return redirect('listing_detail', pk=listing_id)


@login_required
def unsave_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    SavedListing.objects.filter(user=request.user, listing=listing).delete()
    messages.info(request, "Listing removed from saved.")
    return redirect('listing_detail', pk=listing_id)


class SavedListingsView(LoginRequiredMixin, ListView):
    template_name = 'saved_listings.html'
    context_object_name = 'saved_listings'  # 👈 match the template

    def get_queryset(self):
        return SavedListing.objects.filter(user=self.request.user).select_related('listing')


@login_required
def upload_verification(request):
    if request.method == 'POST' and request.FILES.get('uploaded_id'):
        verification, created = ProfileVerification.objects.get_or_create(user=request.user)
        verification.uploaded_id = request.FILES['uploaded_id']
        verification.is_verified = False  # default to unverified
        verification.save()
        messages.success(request, "Verification document submitted.")
        return redirect('view_profile')
    return render(request, 'upload_verification.html')


def search_listings(request):
    query = request.GET.get('q', '')
    price = request.GET.get('price', None)
    lease_duration_min_days = request.GET.get('lease_duration_min_days', None)
    location = request.GET.get('location', '')

    listings = Listing.objects.filter(is_active=True)  # only the ones not deactivated

    if query:
        listings = listings.filter(title__icontains=query)
    if price:
        try:
            price = float(price)
            listings = listings.filter(price__gte=price)
        except ValueError:
            pass
    if lease_duration_min_days:
        try:
            lease_duration_min_days = int(lease_duration_min_days)
            listings = listings.filter(
                available_until__gt=F('available_from') + timedelta(days=lease_duration_min_days)
            )
        except ValueError:
            pass
    if location:
        listings = listings.filter(location__icontains=location)

    return render(request, 'home.html', {'listings': listings, 'query': query})


def compare_prices(request, listing_id):
    listing = Listing.objects.get(id=listing_id)

    # order by price
    listings = Listing.objects.filter(title=listing.title).exclude(id=listing.id).order_by('price')

    return render(request, 'compare_prices.html', {'listing': listing, 'listings': listings})
