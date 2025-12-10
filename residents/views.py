from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Avg, Count, Q
from django.utils import timezone
from .forms import (ResidentRegistrationForm, ServiceRequestForm, NotificationForm, OfficialAddResidentForm,OfficialRecordRequestForm,FamilyForm)
from .models import ResidentProfile, ServiceRequest, Family, AuditLog, Notification, User
import datetime
import csv
import base64
import json
import numpy as np
from io import BytesIO
import face_recognition

# ==========================================
# AUTHENTICATION (Login/Logout)
# ==========================================
def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_superuser or request.user.is_official:
            return redirect('official_dashboard')
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            AuditLog.objects.create(
                user=user, 
                action='LOGIN', 
                details=f"{user.username} logged into the system.",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            
            if user.is_superuser or user.is_official:
                return redirect('official_dashboard')
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    
    return render(request, 'residents/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

# ==========================================
# RESIDENT PAGES (index, register, dashboard)
# ==========================================
def index(request):
    form = ServiceRequestForm()
    context = {
        'request_form': form
    }
    return render(request, 'residents/index.html', context)

@login_required
def dashboard(request):
    try:
        profile = request.user.resident_profile
        my_requests = ServiceRequest.objects.filter(resident=profile).order_by('-date_requested')
        
        form = ServiceRequestForm() 
        
        context = {
            'profile': profile, 
            'requests': my_requests,
            'request_form': form,
            'total_requests': my_requests.count(),
            'pending_count': my_requests.filter(status='PENDING').count(),
            'completed_count': my_requests.filter(status='COMPLETED').count()
        }
        return render(request, 'residents/dashboard.html', context)
    except ResidentProfile.DoesNotExist:
        if request.user.is_superuser or request.user.is_official:
             return redirect('official_dashboard')
        return render(request, 'residents/dashboard.html', {'error': 'No profile found'})

def register_resident(request):
    if request.method == 'POST':
        form = ResidentRegistrationForm(request.POST, request.FILES)
        webcam_data = request.POST.get('webcam_image')

        if form.is_valid():
            profile = form.save(commit=True)
            
            if webcam_data:
                try:
                    format, imgstr = webcam_data.split(';base64,') 
                    ext = format.split('/')[-1] 
                    data = ContentFile(base64.b64decode(imgstr), name='face_snap.' + ext)
                    profile.profile_picture = data
                    profile.save()
                except Exception as e:
                    print(f"Webcam Error: {e}")
            
            if profile.profile_picture:
                try:
                    image = face_recognition.load_image_file(profile.profile_picture.path)
                    encodings = face_recognition.face_encodings(image)
                    if encodings:
                        profile.face_encoding = encodings[0].tolist()
                        profile.save()
                    else:
                        messages.warning(request, "Photo saved, but no face detected.")
                except Exception as e:
                    print(f"AI Error: {e}")

            messages.success(request, "Registration successful! Please wait for admin verification.")
            return redirect('registration_complete')

        else:
            return render(request, 'residents/register.html', {'form': form})
    else:
        form = ResidentRegistrationForm()
    return render(request, 'residents/register.html', {'form': form})

# --- THIS IS THE CORRECTED FUNCTION FOR STEP 4 ---
def registration_complete(request):
    return render(request, 'residents/registration_complete.html')
# ------------------------------------------------


def verify_face(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            webcam_data = data.get('image')
            
            if webcam_data:
                format, imgstr = webcam_data.split(';base64,') 
                image_data = base64.b64decode(imgstr)
                image_file = BytesIO(image_data)
                unknown_image = face_recognition.load_image_file(image_file)
                unknown_encodings = face_recognition.face_encodings(unknown_image)
                
                if len(unknown_encodings) > 0:
                    unknown_encoding = unknown_encodings[0]
                    residents = ResidentProfile.objects.exclude(face_encoding__isnull=True).filter(is_verified=True)
                    
                    for resident in residents:
                        known_encoding = np.array(resident.face_encoding)
                        match = face_recognition.compare_faces([known_encoding], unknown_encoding, tolerance=0.5)
                        
                        if match[0]:
                            return JsonResponse({
                                'status': 'success',
                                'name': f"{resident.user.first_name} {resident.user.last_name}",
                                'resident_id': resident.id
                            })
                    return JsonResponse({'status': 'fail', 'message': 'No match found'})
                else:
                    return JsonResponse({'status': 'fail', 'message': 'No face detected'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'fail'})

def submit_request(request):
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST, request.FILES)
        
        if request.user.is_authenticated and hasattr(request.user, 'resident_profile'):
            resident_id = request.user.resident_profile.id
        else:
            resident_id = request.POST.get('resident_id_input')
            
            if not resident_id:
                messages.error(request, "Resident ID is required for guests.")
                return redirect('index')

        if form.is_valid():
            try:
                resident = ResidentProfile.objects.get(id=resident_id)
                service_request = form.save(commit=False)
                service_request.resident = resident
                service_request.save()
                
                messages.success(request, "Request Submitted Successfully!")
                
                if request.user.is_authenticated:
                    return redirect('dashboard')
                return redirect('index')
            
            except ResidentProfile.DoesNotExist:
                messages.error(request, "Invalid Resident ID.")
                return redirect('index')
        else:
            messages.error(request, "Form is invalid. Please check your entries.")
            return redirect('index')

    return redirect('index')


# ==========================================
# OFFICIAL / ADMIN DASHBOARD
# ==========================================

def is_official(user):
    # Checks for Admin (superuser) or Official
    return user.is_authenticated and (user.is_official or user.is_superuser)

@user_passes_test(is_official)
def official_dashboard(request):
    total_residents = ResidentProfile.objects.filter(is_verified=True).count()
    pending_requests = ServiceRequest.objects.filter(status='PENDING').count()
    families = Family.objects.count()
    processed_today = AuditLog.objects.filter(timestamp__date=timezone.now().date()).count()

    context = {
        'total_residents': total_residents,
        'pending_requests': pending_requests,
        'families': families,
        'processed_today': processed_today,
        'active_page': 'dashboard' 
    }
    return render(request, 'official/dashboard.html', context)

@user_passes_test(is_official)
def manage_residents(request):
    if request.method == 'POST':
        form = OfficialAddResidentForm(request.POST)
        if form.is_valid():
            resident = form.save()
            AuditLog.objects.create(
                user=request.user, 
                action='CREATE_RESIDENT', 
                details=f"Added new resident: {resident.user.username}",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"Resident {resident.user.first_name} added successfully.")
            return redirect('manage_residents')
        else:
            messages.error(request, "Error adding resident. Please check the form.")
    
    form = OfficialAddResidentForm()
    residents = ResidentProfile.objects.filter(is_verified=True).order_by('user__last_name')
    context = {
        'residents': residents,
        'form': form,
        'active_page': 'manage_residents'
    }
    return render(request, 'official/manage_residents.html', context)

@user_passes_test(is_official)
def form_requests(request):
    if request.method == 'POST':
        form = OfficialRecordRequestForm(request.POST)
        if form.is_valid():
            req = form.save()
            AuditLog.objects.create(
                user=request.user, 
                action='RECORD_REQUEST', 
                details=f"Recorded {req.request_type} for {req.resident.user.username}",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, f"Request recorded successfully for {req.resident.user.first_name}.")
            return redirect('form_requests')
    
    form = OfficialRecordRequestForm()
    requests = ServiceRequest.objects.all().order_by('-date_requested')
    context = {
        'requests': requests,
        'form': form,
        'active_page': 'form_requests'
    }
    return render(request, 'official/form_requests.html', context)

@user_passes_test(is_official)
def family_relationships(request):
    families = Family.objects.all()
    context = {
        'families': families,
        'active_page': 'family_relationships'
    }
    return render(request, 'official/family_relationships.html', context)

# ==========================================
# ADMIN-ONLY PAGES
# ==========================================

@user_passes_test(lambda u: u.is_superuser)
def user_accounts(request):
    User = get_user_model()
    accounts = User.objects.filter(is_resident=False).order_by('username')
    context = {
        'accounts': accounts,
        'active_page': 'user_accounts'
    }
    return render(request, 'official/user_accounts.html', context)

@user_passes_test(lambda u: u.is_superuser)
def audit_logs(request):
    logs = AuditLog.objects.all().order_by('-timestamp')
    context = {
        'logs': logs,
        'active_page': 'audit_logs'
    }
    return render(request, 'official/audit_logs.html', context)

@user_passes_test(lambda u: u.is_superuser)
def notifications(request):
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            notification = form.save(commit=False)
            notification.sent_by = request.user
            notification.recipients_count = ResidentProfile.objects.filter(is_verified=True).count()
            notification.save()
            
            AuditLog.objects.create(
                user=request.user, 
                action='SEND_NOTIFICATION', 
                details=f"Sent: {notification.message}",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, "Simulated SMS notification sent!")
            return redirect('notifications')
    else:
        form = NotificationForm()

    sent_notifications = Notification.objects.all().order_by('-timestamp')
    context = {
        'active_page': 'notifications',
        'form': form,
        'sent_notifications': sent_notifications,
        'total_residents': ResidentProfile.objects.filter(is_verified=True).count()
    }
    return render(request, 'official/notifications.html', context)

@user_passes_test(lambda u: u.is_superuser)
def reports(request):
    if request.method == 'POST':
        report_type = request.POST.get('report_type')
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')

        if report_type == 'residents_summary':
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="residents_summary.csv"'
            writer = csv.writer(response)
            writer.writerow(['ID', 'First Name', 'Last Name', 'Age', 'Gender', 'Purok', 'Address', 'Contact', 'Date Joined'])
            
            queryset = ResidentProfile.objects.filter(is_verified=True)
            if date_from:
                queryset = queryset.filter(user__date_joined__gte=date_from)
            if date_to:
                try:
                    date_to_inclusive = datetime.datetime.strptime(date_to, '%Y-%m-%d') + datetime.timedelta(days=1)
                    queryset = queryset.filter(user__date_joined__lt=date_to_inclusive)
                except ValueError:
                    pass 
            for resident in queryset:
                writer.writerow([
                    f"R{resident.id:03d}", resident.user.first_name, resident.user.last_name,
                    resident.age, resident.gender, resident.purok,
                    resident.address, resident.contact_number, resident.user.date_joined.strftime('%Y-%m-%d')
                ])
            
            AuditLog.objects.create(user=request.user, action='GENERATE_REPORT', details="Generated Residents Summary Report")
            return response

    residents = ResidentProfile.objects.filter(is_verified=True)
    total_residents = residents.count()
    gender_split = residents.aggregate(male_count=Count('id', filter=Q(gender='Male')), female_count=Count('id', filter=Q(gender='Female')))
    avg_age_data = residents.aggregate(avg_age=Avg('age'))
    
    requests_qs = ServiceRequest.objects.all()
    families_qs = Family.objects.all()
    total_families = families_qs.count()
    total_members = residents.count()

    context = {
        'active_page': 'reports',
        'stats': {
            'total_residents': total_residents,
            'avg_age': avg_age_data['avg_age'],
            'male_count': gender_split['male_count'],
            'female_count': gender_split['female_count'],
            'total_requests': requests_qs.count(),
            'pending_requests': requests_qs.filter(status='PENDING').count(),
            'completed_requests': requests_qs.filter(status='COMPLETED').count(),
            'total_families': total_families,
            'total_members': total_members,
            'avg_family_size': (total_members / total_families) if total_families > 0 else 0,
        }
    }
    return render(request, 'official/reports.html', context)

# ==========================================
# VERIFICATION QUEUE (For Officials)
# ==========================================
@user_passes_test(is_official)
def verification_queue(request):
    pending_residents = ResidentProfile.objects.filter(is_verified=False).order_by('user__date_joined')
    context = {
        'pending_residents': pending_residents,
        'active_page': 'dashboard'
    }
    return render(request, 'official/verification_queue.html', context)

@user_passes_test(is_official)
def approve_resident(request, resident_id):
    profile = get_object_or_404(ResidentProfile, id=resident_id)
    profile.is_verified = True
    profile.save()
    
    AuditLog.objects.create(user=request.user, action='UPDATE_USER', details=f"Approved and activated resident: {profile.user.username}", ip_address=request.META.get('REMOTE_ADDR'))
    messages.success(request, f"Resident {profile.user.first_name} verified successfully!")
    return redirect('verification_queue')

@user_passes_test(is_official)
def reject_resident(request, resident_id):
    profile = get_object_or_404(ResidentProfile, id=resident_id)
    user = profile.user
    
    AuditLog.objects.create(user=request.user, action='REJECT_USER', details=f"Rejected and deleted resident: {user.username}", ip_address=request.META.get('REMODE_ADDR'))
    
    profile.delete()
    user.delete()
    messages.error(request, f"Resident {user.username} has been rejected and deleted.")
    return redirect('verification_queue')


# ==========================================
# SERVICE REQUEST WORKFLOW (For Officials)
# ==========================================

@user_passes_test(is_official)
def approve_request(request, request_id):
    req = get_object_or_404(ServiceRequest, id=request_id)
    req.status = 'APPROVED'
    req.save()
    AuditLog.objects.create(user=request.user, action='UPDATE_REQUEST', details=f"Approved {req.request_type} for {req.resident.user.username}", ip_address=request.META.get('REMOTE_ADDR'))
    messages.success(request, f"Request FR{req.id:03d} approved.")
    return redirect('form_requests')

@user_passes_test(is_official)
def complete_request(request, request_id):
    req = get_object_or_404(ServiceRequest, id=request_id)
    req.status = 'COMPLETED'
    req.save()
    AuditLog.objects.create(user=request.user, action='UPDATE_REQUEST', details=f"Completed {req.request_type} for {req.resident.user.username}", ip_address=request.META.get('REMOTE_ADDR'))
    messages.success(request, f"Request FR{req.id:03d} marked as completed.")
    return redirect('form_requests')

@user_passes_test(is_official)
def family_relationships(request):
    families = Family.objects.all().order_by('-id')
    no_family_residents = ResidentProfile.objects.filter(family_members__isnull=True, is_verified=True)
    form = FamilyForm()
    
    context = {
        'families': families,
        'no_family_residents' : no_family_residents,
        'form': form,
        'active_page': 'family_relationships'
    }
    return render(request, 'official/family_relationships.html', context)

@user_passes_test(is_official)
def add_family(request):
    if request.method == 'POST':
        form = FamilyForm(request.POST)
        if form.is_valid():
            family = form.save()
            
            head_resident = family.head_of_family
            family.members.add(head_resident) 

            AuditLog.objects.create(
                user=request.user, 
                action='CREATE_FAMILY', 
                details=f"Created family ID {family.id}",
                ip_address=request.META.get('REMOTE_ADDR')
            )
            messages.success(request, "Family created successfully.")
    return redirect('family_relationships')

@user_passes_test(is_official)
def update_family(request, family_id):
    family = get_object_or_404(Family, id=family_id)
    if request.method == 'POST':
        form = FamilyForm(request.POST, instance=family)
        if form.is_valid():
            form.save()
            messages.success(request, "Family details updated.")
        else:
            messages.error(request, "Error updating family.")
    return redirect('family_relationships')

@user_passes_test(is_official)
def delete_family(request, family_id):
    family = get_object_or_404(Family, id=family_id)
    family.delete()
    
    messages.success(request, "Family record deleted.")
    return redirect('family_relationships')

@user_passes_test(is_official)
def add_member_to_family(request, family_id):
    if request.method == 'POST':
        family = get_object_or_404(Family, id=family_id)
        resident_id = request.POST.get('resident_id')
        
        try:
            resident = ResidentProfile.objects.get(id=resident_id)
            
            family.members.add(resident)
            
            messages.success(request, f"Added {resident.user.first_name} to the family.")
        except ResidentProfile.DoesNotExist:
            messages.error(request, "Resident not found.")
            
    return redirect('family_relationships')

@user_passes_test(is_official)
def remove_member_from_family(request, resident_id):
    try:
        resident = ResidentProfile.objects.get(id=resident_id)
        
        resident.family_members.clear()
        
        messages.warning(request, f"Removed {resident.user.first_name} from the family.")
    except ResidentProfile.DoesNotExist:
        messages.error(request, "Resident not found.")
        
    return redirect('family_relationships')