from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from adminpanel.models import ContactMessage, FeedbackMessage

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = FeedbackMessage
        fields = [
            'name',
            'email',
            'message'
        ]
        widgets = {
            'name': forms.TextInput(
                attrs={'class':'form-control', 'placeholder': 'Your Name'}
            ),
            'email': forms.EmailInput(
                attrs={'class':'form-control', 'placeholder': 'Your Email'}
            ),
            'message': forms.Textarea(
                attrs={'class':'form-control', 'placeholder': 'Your Message', 'rows': 5}
            )
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = [
            'name',
            'email',
            'subject',
            'message',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Your Message', 'rows': 5}),
        }

class BloggerRegistrationForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:        
        model = User
        fields = [
            'username',
            'email',
            'password1',  
            'password2',    
        ]

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('A user with this email address already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            
        return user