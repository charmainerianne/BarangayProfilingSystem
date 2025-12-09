from django import forms
from .models import User, ResidentProfile, ServiceRequest, Notification,  Family

# --- THIS IS YOUR EXISTING RESIDENT REGISTRATION FORM ---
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

# --- THIS IS YOUR EXISTING SERVICE REQUEST FORM ---
class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        # Add the new document field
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
        # Fields an official would fill out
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
        profile.is_verified = True # Automatically verify residents added by officials
        if commit:
            profile.save()
        return profile

# --- NEW FORM FOR OFFICIALS TO RECORD A REQUEST (Use Case 3) ---
class OfficialRecordRequestForm(forms.ModelForm):
    # Field to select an existing, verified resident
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
        # Link the selected resident to the request
        instance.resident = self.cleaned_data['resident_id']
        if commit:
            instance.save()
        return instance

class FamilyForm(forms.ModelForm):
    # Members field: only residents without a family or current members when editing
    members = forms.ModelMultipleChoiceField(
        queryset=ResidentProfile.objects.none(),
        widget=forms.SelectMultiple(attrs={"class": "form-select", "size": "8"}),
        required=True,
        label="Family Members"
    )

    # Head of family: must be selected from the members
    head_of_family = forms.ModelChoiceField(
        queryset=ResidentProfile.objects.none(),
        required=False,
        label="Head of Family"
    )

    class Meta:
        model = Family
        fields = ['head_of_family', 'members', 'address']

    def __init__(self, *args, **kwargs):
        editing = kwargs.pop("editing", False)
        super().__init__(*args, **kwargs)

        if editing:
            # Edit: members = current members + residents without a family
            current_members = self.instance.members.all()
            no_family = ResidentProfile.objects.filter(family_members__isnull=True)
            self.fields['members'].queryset = (current_members | no_family).distinct()

            # Head must be in members
            self.fields['head_of_family'].queryset = self.fields['members'].queryset
            self.fields['head_of_family'].initial = self.instance.head_of_family

            # Show Family ID (disabled)
            self.fields['family_id_number'] = forms.CharField(
                initial=self.instance.family_id_number,
                disabled=True,
                required=False,
                label="Family ID"
            )
        else:
            # Add: only residents without a family
            self.fields['members'].queryset = ResidentProfile.objects.filter(family_members__isnull=True)
            # Head will be chosen from members after POST
            self.fields['head_of_family'].queryset = ResidentProfile.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        head = cleaned_data.get("head_of_family")
        members = cleaned_data.get("members")

        # Validation: head must be in members
        if head and members and head not in members:
            self.add_error(
                "head_of_family",
                "Head of family must be selected from the Members list."
            )
        return cleaned_data



class OfficialEditResidentForm(forms.ModelForm):
    # Fields from the related User model
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = ResidentProfile
        fields = [
            "first_name", "last_name", "email",   # User fields
            "middle_name", "suffix", "birthdate", "age", "gender", 
            "contact_number", "civil_status", "education_level", 
            "job_status", "purok", "family_members_count", 
            "has_business", "address"
        ]
        widgets = {
            "middle_name": forms.TextInput(attrs={"class": "form-control"}),
            "suffix": forms.TextInput(attrs={"class": "form-control"}),
            "birthdate": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "age": forms.NumberInput(attrs={"class": "form-control"}),
            "gender": forms.Select(attrs={"class": "form-select"}),
            "contact_number": forms.TextInput(attrs={"class": "form-control"}),
            "civil_status": forms.Select(attrs={"class": "form-select"}),
            "education_level": forms.Select(attrs={"class": "form-select"}),
            "job_status": forms.Select(attrs={"class": "form-select"}),
            "purok": forms.TextInput(attrs={"class": "form-control"}),
            "family_members_count": forms.NumberInput(attrs={"class": "form-control"}),
            "has_business": forms.RadioSelect(choices=[(True, "Yes"), (False, "No")]),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        # Expect a 'user_instance' to handle User fields
        user_instance = kwargs.pop("user_instance", None)
        super().__init__(*args, **kwargs)

        if user_instance:
            self.fields["first_name"].initial = user_instance.first_name
            self.fields["last_name"].initial = user_instance.last_name
            self.fields["email"].initial = user_instance.email

    def save(self, commit=True):
        # Save the ResidentProfile instance
        resident = super().save(commit=False)

        # Save the related User fields
        user = resident.user
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()
            resident.save()
        return resident


class FamilyEditForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=ResidentProfile.objects.none(),
        widget=forms.SelectMultiple(attrs={"class": "form-select", "size": "8"}),
        required=True,
        label="Family Members"
    )

    head_of_family = forms.ModelChoiceField(
        queryset=ResidentProfile.objects.none(),
        required=False,
        label="Head of Family"
    )

    class Meta:
        model = Family
        fields = ['head_of_family', 'members', 'address']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance:
            # Current members
            current_members = self.instance.members.all()

            # Residents without a family
            available_residents = ResidentProfile.objects.filter(family_members__isnull=True)

            # Members list = current members + available residents
            all_possible_members = (current_members | available_residents).distinct()

            self.fields['members'].queryset = all_possible_members
            self.fields['members'].initial = current_members

            # Head of family: ONLY current members
            self.fields['head_of_family'].queryset = current_members
            self.fields['head_of_family'].initial = self.instance.head_of_family

            # Display Family ID
            self.fields['family_id_number'] = forms.CharField(
                initial=self.instance.family_id_number,
                disabled=True,
                required=False,
                label="Family ID"
            )
