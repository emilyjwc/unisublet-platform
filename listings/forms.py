from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Listing, Application, Message, Review, UserProfile

# Dropdown choices for US universities
US_UNIVERSITIES = [
    ('', 'Select your university'),
    ('PRINCETON', 'Princeton University'),
    ('MIT', 'Massachusetts Institute of Technology'),
    ('HARVARD', 'Harvard University'),
    ('STANFORD', 'Stanford University'),
    ('YALE', 'Yale University'),
    ('UCHICAGO', 'University of Chicago'),
    ('UPENN', 'University of Pennsylvania'),
    ('CALTECH', 'California Institute of Technology'),
    ('DUKE', 'Duke University'),
    ('JOHNS_HOPKINS', 'Johns Hopkins University'),
    ('NORTHWESTERN', 'Northwestern University'),
    ('DARTMOUTH', 'Dartmouth College'),
    ('BROWN', 'Brown University'),
    ('VANDERBILT', 'Vanderbilt University'),
    ('RICE', 'Rice University'),
    ('WASHU', 'Washington University in St. Louis'),
    ('CORNELL', 'Cornell University'),
    ('COLUMBIA', 'Columbia University'),
    ('NOTRE_DAME', 'University of Notre Dame'),
    ('UCLA', 'University of California, Los Angeles'),
    ('UC_BERKELEY', 'University of California, Berkeley'),
    ('UMICH', 'University of Michigan, Ann Arbor'),
    ('UNC', 'University of North Carolina at Chapel Hill'),
    ('GEORGETOWN', 'Georgetown University'),
    ('EMORY', 'Emory University'),
    ('USC', 'University of Southern California'),
    ('NYU', 'New York University'),
    ('CARNEGIE_MELLON', 'Carnegie Mellon University'),
    ('TUFTS', 'Tufts University'),
    ('WAKE_FOREST', 'Wake Forest University'),
    ('UIUC', 'University of Illinois Urbana-Champaign'),
    ('UCB', 'University of California, Berkeley'),
    ('CMU', 'Carnegie Mellon University'),
    ('OTHER', 'Other'),
]


# Form for creating/editing a listing
class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ['title', 'description', 'price', 'address', 'available_from', 'available_until']
        widgets = {
            'available_from': forms.DateInput(attrs={'type': 'date'}),
            'available_until': forms.DateInput(attrs={'type': 'date'}),
        }


# Form for applying for a sublease
class ApplicationForm(forms.ModelForm):
    preferred_start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="Preferred Start Date"
    )
    preferred_end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label="Preferred End Date"
    )

    class Meta:
        model = Application
        fields = ['preferred_start_date', 'preferred_end_date', 'message']

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('preferred_start_date')
        end = cleaned_data.get('preferred_end_date')

        if not start or not end:
            raise ValidationError("Both preferred start and end dates are required.")

        if start > end:
            raise ValidationError("Start date cannot be after end date.")


# Form for sending messages
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']


# Form for submitting a review
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']


# Form for updating user profile
class UserProfileForm(forms.ModelForm):
    username = forms.CharField(max_length=150, label="Username")
    email = forms.EmailField(label="Email")
    university = forms.ChoiceField(choices=US_UNIVERSITIES, required=False)

    class Meta:
        model = UserProfile
        fields = ['profile_picture', 'university', 'bio', 'contact_info']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['username'].initial = user.username
        self.fields['email'].initial = user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.username = self.cleaned_data['username']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile.save()
        return profile


# Form for user registration with .edu email validation
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'pattern': '.+@.+\.edu',
            'title': 'Please use a .edu email address'
        })
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
