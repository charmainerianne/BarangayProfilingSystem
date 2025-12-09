from django.urls import path
from . import views
from residents.views import (
    official_family_list,
    official_add_family,
    official_edit_family
)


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
    path('official/families/', views.family_relationships, name='family_relationships'),
    
    # --- Admin-Only Pages ---
    path('official/users/', views.user_accounts, name='user_accounts'),
    path('official/logs/', views.audit_logs, name='audit_logs'),
    path('official/notifications/', views.notifications, name='notifications'),
    path('official/reports/', views.reports, name='reports'),
    
    # --- Official Actions ---
    path('official/verification/', views.verification_queue, name='verification_queue'),
    path('official/approve/<int:resident_id>/', views.approve_resident, name='approve_resident'),
    path('official/reject/<int:resident_id>/', views.reject_resident, name='reject_resident'),
    path('residents/<int:id>/', views.view_resident, name='view_resident'),
    path('residents/<int:id>/edit/', views.edit_resident, name='edit_resident'),
    path('families/delete/<int:family_id>/', views.official_delete_family, name='official_delete_family'),
    path('families/', official_family_list, name='official_family_relationships'),
    path('families/add/', official_add_family, name='official_add_family'),
    path('families/edit/<int:family_id>/', official_edit_family, name='official_edit_family'),
    
    # --- THESE ARE THE MISSING LINES ---
    path('official/requests/approve/<int:request_id>/', views.approve_request, name='approve_request'),
    path('official/requests/complete/<int:request_id>/', views.complete_request, name='complete_request'),
]