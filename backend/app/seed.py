"""Seed demo data: organizations (Gaza-wide, domain-based) + demo admin/org login accounts.
Run with: python -m app.seed
"""
from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Category, Organization, User, UserRole

# Every organization serves the entire Gaza Strip. There is no geographic coverage
# field - each org is selected purely by which domain (Category) it is responsible
# for; the incident itself carries the specific location.
DEMO_ORGS = [
    {
        "name": "Food Assistance Organization",
        "category": Category.food,
        "responsibility": "Food shortages, access to food, and food distribution problems.",
        "login": "food-org@report2response.example.com",
        "password": "FoodOrgDemo123!",
    },
    {
        "name": "Water & Sanitation Authority",
        "category": Category.water,
        "responsibility": "Water availability, drinking water quality, contamination, and water infrastructure.",
        "login": "water-org@report2response.example.com",
        "password": "WaterOrgDemo123!",
    },
    {
        "name": "Sanitation & Waste Management Organization",
        "category": Category.sanitation,
        "responsibility": "Waste collection, sanitation services, and sewage-related problems.",
        "login": "sanitation-org@report2response.example.com",
        "password": "SanitationOrgDemo123!",
    },
    {
        "name": "Medical & Healthcare Organization",
        "category": Category.health,
        "responsibility": "Medication shortages, medical supplies, healthcare access, and medical services.",
        "login": "health-org@report2response.example.com",
        "password": "HealthOrgDemo123!",
    },
    {
        "name": "Shelter & Housing Organization",
        "category": Category.shelter,
        "responsibility": "Emergency shelter, housing damage, tents, and accommodation needs.",
        "login": "shelter-org@report2response.example.com",
        "password": "ShelterOrgDemo123!",
    },
    {
        "name": "Energy & Utilities Organization",
        "category": Category.electricity,
        "responsibility": "Electricity, fuel, power outages, and essential utilities.",
        "login": "energy-org@report2response.example.com",
        "password": "EnergyOrgDemo123!",
    },
    {
        "name": "Infrastructure Organization",
        "category": Category.roads,
        "responsibility": "Roads, damaged public buildings, and public infrastructure problems.",
        "login": "infrastructure-org@report2response.example.com",
        "password": "InfrastructureOrgDemo123!",
    },
    {
        "name": "Telecommunications Organization",
        "category": Category.telecommunications,
        "responsibility": "Internet, mobile network, and telecommunications outages.",
        "login": "telecom-org@report2response.example.com",
        "password": "TelecomOrgDemo123!",
    },
    {
        "name": "Education Organization",
        "category": Category.education,
        "responsibility": "Schools, educational facilities, learning resources, and education services.",
        "login": "education-org@report2response.example.com",
        "password": "EducationOrgDemo123!",
    },
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        credentials = ["Admin login:        admin@report2response.example.com / AdminDemo123!"]

        for org_data in DEMO_ORGS:
            login, password = org_data["login"], org_data["password"]
            org_fields = {k: v for k, v in org_data.items() if k not in ("login", "password")}

            org = db.query(Organization).filter(Organization.name == org_data["name"]).first()
            if not org:
                org = Organization(**org_fields)
                db.add(org)
                db.flush()

            if not db.query(User).filter(User.email == login).first():
                db.add(User(
                    email=login,
                    hashed_password=hash_password(password),
                    role=UserRole.organization,
                    organization_id=org.id,
                ))
            credentials.append(f"Org login ({org.name:<42}): {login} / {password}")

        if not db.query(User).filter(User.email == "admin@report2response.example.com").first():
            db.add(User(
                email="admin@report2response.example.com",
                hashed_password=hash_password("AdminDemo123!"),
                role=UserRole.admin,
            ))

        db.commit()
        print("Seed complete.\n")
        for line in credentials:
            print(line)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
