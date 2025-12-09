from django.contrib.auth import get_user_model
from residents.models import ResidentProfile, Family, ServiceRequest, AuditLog
from django.utils import timezone
import random

User = get_user_model()

print("Starting seeding...")

# Sample data
first_names = ["Juan", "Maria", "Pedro", "Ana", "Jose"]
middle_names = ["Santos", "Reyes", "Dela", "Garcia", "Torres"]
last_names = ["Cruz", "Santos", "Reyes", "Dela Cruz", "Garcia"]
suffixes = ["", "", "Jr.", "", "III"]
genders = ["Male", "Female"]
civil_statuses = ["Single", "Married", "Widowed", "Separated"]
education_levels = ["Elementary", "High School", "College", "Vocational", "None"]
jobs = ["Employed", "Unemployed", "Self-Employed", "Student"]
puroks = ["Purok 1", "Purok 2", "Purok 3", "Purok 4", "Purok 5"]
requests = ["Barangay Clearance", "Indigency Certificate", "Residency Certificate"]

def create_resident(i):
    username = f"user{i}"
    password = "password123"

    # Step 1 — Create User
    user = User.objects.create_user(
        username=username,
        password=password,
        first_name=first_names[i],
        last_name=last_names[i],
        is_resident=True
    )

    # Step 2 — Create Resident Profile
    profile = ResidentProfile.objects.create(
        user=user,
        middle_name=middle_names[i],
        suffix=suffixes[i],
        birthdate=f"199{i}-0{(i % 5) + 1}-15",
        contact_number=f"0917{random.randint(1000000, 9999999)}",
        age=25 + i,
        gender=random.choice(genders),
        date_today=timezone.now().date(),
        civil_status=random.choice(civil_statuses),
        education_level=random.choice(education_levels),
        job_status=random.choice(jobs),
        purok=random.choice(puroks),
        family_members_count=random.randint(1, 6),
        has_business=bool(i % 2),
        address=f"{random.randint(50,200)} Sample Street, Barangay Sample",
        is_verified=(i % 2 == 0),
    )

    # Step 3 — Create Family (each resident is a head)
    family = Family.objects.create(
        family_id_number=f"FAM-{1000+i}",
        head_of_family=profile,
        address=profile.address
    )
    family.members.add(profile)

    # Step 4 — Create 1–2 Service Requests
    for _ in range(random.randint(1, 2)):
        req_type = random.choice(requests)
        req = ServiceRequest.objects.create(
            resident=profile,
            request_type=req_type,
            reason="Automatically generated test request",
            status=random.choice(["PENDING", "APPROVED", "COMPLETED", "REJECTED"])
        )

        # Step 5 — Audit Log for each request
        AuditLog.objects.create(
            user=user,
            action="RECORD_REQUEST",
            details=f"Created service request for {req_type}"
        )

    print(f"[OK] Created {username} (verified={profile.is_verified})")

    return profile


# Generate exactly 5 residents
for i in range(5):
    create_resident(i)

print("\nSeeding complete! ✅")
