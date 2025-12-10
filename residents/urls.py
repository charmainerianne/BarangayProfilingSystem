from django.urls import path
from . import views

urlpatterns = [
    # --- Resident-Facing Pages ---
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # --- Registration Workflow ---
    path('register/', views.register_resident, name='register_resident'),
    path('register/complete/', views.registration_complete, name='registration_complete'),
    
    # --- Resident API/Actions ---
    path('verify_face/', views.verify_face, name='verify_face'),
    path('submit_request/', views.submit_request, name='submit_request'),
    
    # --- Official/Admin Dashboard ---
    path('official/', views.official_dashboard, name='official_dashboard'),
    path('official/residents/', views.manage_residents, name='manage_residents'),
    path('official/requests/', views.form_requests, name='form_requests'),
    
    # --- Admin-Only Pages ---
    path('official/users/', views.user_accounts, name='user_accounts'),
    path('official/logs/', views.audit_logs, name='audit_logs'),
    path('official/notifications/', views.notifications, name='notifications'),
    path('official/reports/', views.reports, name='reports'),
    
    # --- Official Actions ---
    path('official/verification/', views.verification_queue, name='verification_queue'),
    path('official/approve/<int:resident_id>/', views.approve_resident, name='approve_resident'),
    path('official/reject/<int:resident_id>/', views.reject_resident, name='reject_resident'),
    path('official/families/', views.family_relationships, name='family_relationships'),
    path('official/families/add/', views.add_family, name='add_family'),
    path('official/families/update/<int:family_id>/', views.update_family, name='update_family'),
    path('official/families/delete/<int:family_id>/', views.delete_family, name='delete_family'),
    path('official/families/add_member/<int:family_id>/', views.add_member_to_family, name='add_member_to_family'),
    path('official/families/remove_member/<int:resident_id>/', views.remove_member_from_family, name='remove_member_from_family'),
    
    # --- THESE ARE THE MISSING LINES ---
    path('official/requests/approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('official/requests/complete/<int:request_id>/', views.complete_request, name='complete_request'),
]