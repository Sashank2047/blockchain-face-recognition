from django import forms
from .models import PoliceStation, PoliceOfficer, Criminal


class AdminLoginForm(forms.Form):
    username = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Admin Username', 'id': 'id_username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password', 'id': 'id_password'})
    )


class StationForm(forms.ModelForm):
    class Meta:
        model = PoliceStation
        fields = ['station_state', 'station_city', 'station_name', 'station_locality',
                  'station_areacode', 'station_contact']
        widgets = {
            'station_state':    forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'station_city':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'station_name':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Station Name'}),
            'station_locality': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Locality'}),
            'station_areacode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Area Code'}),
            'station_contact':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact Number'}),
        }


class OfficerForm(forms.ModelForm):
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'})
    )

    class Meta:
        model = PoliceOfficer
        fields = ['officer_station', 'officer_badgeno', 'officer_name', 'officer_email',
                  'officer_contact', 'officer_profile_pic', 'officer_password']
        widgets = {
            'officer_station':     forms.Select(attrs={'class': 'form-select'}),
            'officer_badgeno':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Badge No.'}),
            'officer_name':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'officer_email':       forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'officer_contact':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact'}),
            'officer_profile_pic': forms.FileInput(attrs={'class': 'form-control'}),
            'officer_password':    forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get('officer_password')
        cpwd = cleaned_data.get('confirm_password')
        if pwd and cpwd and pwd != cpwd:
            self.add_error('confirm_password', 'Passwords do not match.')
        return cleaned_data


class CriminalForm(forms.ModelForm):
    class Meta:
        model = Criminal
        fields = ['criminal_aadhar', 'criminal_name', 'criminal_email', 'criminal_contact',
                  'criminal_city', 'criminal_state', 'criminal_profile', 'crime_type',
                  'crime_description', 'crime_date']
        widgets = {
            'criminal_aadhar':      forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Aadhar No (12 digits)', 'maxlength': '12'}),
            'criminal_name':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'criminal_email':       forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'criminal_contact':     forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'}),
            'criminal_city':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'criminal_state':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'criminal_profile':     forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'crime_type':           forms.Select(attrs={'class': 'form-select'}),
            'crime_description':    forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the crime...'}),
            'crime_date':           forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class OfficerLoginForm(forms.Form):
    officer_badgeno = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Badge Number', 'id': 'id_badgeno'})
    )
    officer_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password', 'id': 'id_officer_password'})
    )


class OTPVerifyForm(forms.Form):
    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control otp-input', 'placeholder': '6-digit OTP',
            'maxlength': '6', 'id': 'id_otp', 'autocomplete': 'one-time-code'
        })
    )


class FaceSearchForm(forms.Form):
    query_image = forms.ImageField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*', 'id': 'id_query_image'})
    )
