from django import forms
from .models import User, ResidentProfile, ServiceRequest, Notification, Family

class ResidentRegistrationForm(forms.ModelForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username', 'required': 'required'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password', 'required': 'required'}))
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter first name', 'required': 'required'}))
    last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter last name', 'required': 'required'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@email.com', 'required': 'required'}))

    class Meta:
        model = ResidentProfile
        fields = [
            'date_today',
            'age', 
            'middle_name', 
            'suffix', 
            'birthdate', 
            'contact_number', 
            'civil_status', 
            'education_level', 
            'job_status', 
            'purok', 
            'family_members_count', 
            'has_business', 
            'valid_id', 
            'profile_picture',
            'address'
        ]
        
        widgets = {
            'date_today': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 25', 'required': 'required'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter middle name (optional)'}),
            'suffix': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Jr., Sr., III'}),
            'birthdate': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'required': 'required'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 9123456789', 'required': 'required'}),
            'civil_status': forms.Select(attrs={'class': 'form-select', 'required': 'required'}),
            'education_level': forms.Select(attrs={'class': 'form-select', 'required': 'required'}),
            'job_status': forms.Select(attrs={'class': 'form-select', 'required': 'required'}),
            'purok': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter purok/zone', 'required': 'required'}),
            'family_members_count': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1', 'required': 'required'}),
            'has_business': forms.RadioSelect(choices=[(True, 'Yes'), (False, 'No')]), # Handled by custom HTML
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter complete address', 'required': 'required'}),
            'valid_id': forms.FileInput(attrs={'class': 'form-control', 'required': 'required'}),
            'profile_picture': forms.HiddenInput(attrs={'required': 'required'}),
        }

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data['email'],
            is_resident=True
        )
        
        profile = super().save(commit=False)
        profile.user = user
        profile.has_business = self.cleaned_data.get('has_business') == 'True'
        
        if commit:
            profile.save()
        return profile

class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = ['request_type', 'reason', 'supporting_document']
        widgets = {
            'request_type': forms.Select(attrs={'class': 'form-select'}, 
                                         choices=[('Barangay Clearance', 'Barangay Clearance'), 
                                                  ('Certificate of Indigency', 'Certificate of Indigency'), 
                                                  ('Business Permit', 'Business Permit'),
                                                  ('Certificate of Residency', 'Certificate of Residency')]),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Please describe the reason for your request...'}),
            'supporting_document': forms.FileInput(attrs={'class': 'form-control'}),
        }

# --- THIS IS YOUR EXISTING NOTIFICATION FORM ---
class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Type your SMS message here...'
            })
        }

# --- NEW FORM FOR OFFICIALS TO ADD RESIDENTS (Use Case 2) ---
class OfficialAddResidentForm(forms.ModelForm):
    # User fields
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'required': 'required'}))
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}))
    last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}), required=False)

    class Meta:
        model = ResidentProfile
        fields = [
            'age', 'gender', 'middle_name', 'suffix', 'birthdate', 'contact_number', 
            'civil_status', 'education_level', 'job_status', 'purok', 
            'family_members_count', 'has_business', 'address'
        ]
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'suffix': forms.TextInput(attrs={'class': 'form-control'}),
            'birthdate': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control'}),
            'civil_status': forms.Select(attrs={'class': 'form-select'}),
            'education_level': forms.Select(attrs={'class': 'form-select'}),
            'job_status': forms.Select(attrs={'class': 'form-select'}),
            'purok': forms.TextInput(attrs={'class': 'form-control'}),
            'family_members_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'has_business': forms.RadioSelect(choices=[(True, 'Yes'), (False, 'No')]),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def save(self, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data['email'],
            is_resident=True
        )
        profile = super().save(commit=False)
        profile.user = user
        profile.is_verified = True
        if commit:
            profile.save()
        return profile

# --- NEW FORM FOR OFFICIALS TO RECORD A REQUEST (Use Case 3) ---
class OfficialRecordRequestForm(forms.ModelForm):
    resident_id = forms.ModelChoiceField(
        queryset=ResidentProfile.objects.filter(is_verified=True),
        label="Select Resident",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = ServiceRequest
        fields = ['resident_id', 'request_type', 'reason']
        widgets = {
            'request_type': forms.Select(attrs={'class': 'form-select'}, 
                                         choices=[('Barangay Clearance', 'Barangay Clearance'), 
                                                  ('Certificate of Indigency', 'Certificate of Indigency'), 
                                                  ('Business Permit', 'Business Permit')]),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Purpose of request...'}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.resident = self.cleaned_data['resident_id']
        if commit:
            instance.save()
        return instance

class FamilyForm(forms.ModelForm):
    class Meta:
        model = Family
        fields = ['head_of_family', 'address']
        widgets = {
            'head_of_family': forms.Select(attrs={'class': 'form-select'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter complete address'}),
        }

    def __init__(self, *args, **kwargs):
        super(FamilyForm, self).__init__(*args, **kwargs)
        self.fields['head_of_family'].queryset = ResidentProfile.objects.filter(is_verified=True)
        self.fields['head_of_family'].label_from_instance = lambda obj: f"{obj.user.first_name} {obj.user.last_name}"