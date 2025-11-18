from django.contrib import admin
from .models import User, ResidentProfile, ServiceRequest, Family, AuditLog

# Register your models here.
admin.site.register(User)
admin.site.register(ResidentProfile)
admin.site.register(ServiceRequest)
admin.site.register(Family)
admin.site.register(AuditLog)