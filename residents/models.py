from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# Create your models here.

# 1. Custom User Model to handle Roles (Resident vs Official vs Admin)
class User(AbstractUser):
    is_resident = models.BooleanField(default=False)
    is_official = models.BooleanField(default=False)
    # 'is_superuser' already exists in Django for Admins

# 2. The Resident Profile (Linked to the User Login)
class ResidentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='resident_profile')
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    suffix = models.CharField(max_length=10, blank=True, null=True)
    birthdate = models.DateField(null=True, blank=True)
    contact_number = models.CharField(max_length=15, null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], null=True, blank=True)
    date_today = models.DateField(null=True, blank=True)    
    civil_status = models.CharField(max_length=20, choices=[('Single', 'Single'), ('Married', 'Married'), ('Widowed', 'Widowed'), ('Separated', 'Separated')])
    education_level = models.CharField(max_length=50, choices=[('Elementary', 'Elementary'), ('High School', 'High School'), ('College', 'College'), ('Vocational', 'Vocational'), ('None', 'None')], null=True)
    job_status = models.CharField(max_length=50, choices=[('Employed', 'Employed'), ('Unemployed', 'Unemployed'), ('Self-Employed', 'Self-Employed'), ('Student', 'Student')], null=True)
    purok = models.CharField(max_length=50, null=True)
    family_members_count = models.IntegerField(default=1)
    has_business = models.BooleanField(default=False)
    address = models.TextField(null=True, blank=True)
    
    # Verification
    valid_id = models.ImageField(upload_to='residents/ids/', null=True, blank=True)
    profile_picture = models.ImageField(upload_to='residents/faces/', null=True, blank=True)
    face_encoding = models.JSONField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

class Family(models.Model):
    family_id_number = models.CharField(max_length=20, unique=True, blank=True, null=True)
    head_of_family = models.OneToOneField(ResidentProfile, on_delete=models.SET_NULL, null=True, related_name='family_head')
    members = models.ManyToManyField(ResidentProfile, related_name='family_members')
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        if self.head_of_family:
            return f"Family of {self.head_of_family.user.last_name}"
        return f"Family {self.id}"

class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('COMPLETED', 'Completed'), # 'Completed' or 'Released'
        ('REJECTED', 'Rejected'),
    ]
    resident = models.ForeignKey(ResidentProfile, on_delete=models.CASCADE)
    request_type = models.CharField(max_length=100)
    reason = models.TextField()
    supporting_document = models.FileField(upload_to='requests/documents/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    date_requested = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.request_type} - {self.resident}"

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('LOGIN', 'Login'),
        ('CREATE_RESIDENT', 'Create Resident'),
        ('UPDATE_USER', 'Update User'),
        ('REJECT_USER', 'Reject User'),
        ('RECORD_REQUEST', 'Record Request'),
        ('UPDATE_REQUEST', 'Update Request'),
        ('GENERATE_REPORT', 'Generate Report'),
        ('SEND_NOTIFICATION', 'Send Notification'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    details = models.TextField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.action}"

class Notification(models.Model):
    sent_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    message = models.TextField()
    recipients_count = models.IntegerField(default=0)
    type = models.CharField(max_length=10, default='SMS')
    status = models.CharField(max_length=10, default='Sent')
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification sent by {self.sent_by} at {self.timestamp}"