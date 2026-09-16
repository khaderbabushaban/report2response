import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.auth import hash_password
from app.models import Category, Organization, User, UserRole

TEST_DB_URL = "sqlite:///:memory:"


@pytest.fixture()
def db_session():
    engine = create_engine(
        TEST_DB_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded_orgs(db_session):
    food = Organization(name="Food Assistance Organization", category=Category.food, responsibility="Food shortages and distribution.")
    water = Organization(name="Water & Sanitation Authority", category=Category.water, responsibility="Water availability and quality.")
    sanitation = Organization(name="Sanitation & Waste Management Organization", category=Category.sanitation, responsibility="Waste and sanitation.")
    health = Organization(name="Medical & Healthcare Organization", category=Category.health, responsibility="Medical emergencies and healthcare access.")
    shelter = Organization(name="Shelter & Housing Organization", category=Category.shelter, responsibility="Shelter and housing needs.")
    energy = Organization(name="Energy & Utilities Organization", category=Category.electricity, responsibility="Electricity and utilities.")
    roads = Organization(name="Infrastructure Organization", category=Category.roads, responsibility="Roads and public infrastructure.")
    telecom = Organization(name="Telecommunications Organization", category=Category.telecommunications, responsibility="Internet and network outages.")
    education = Organization(name="Education Organization", category=Category.education, responsibility="Schools and education services.")
    db_session.add_all([food, water, sanitation, health, shelter, energy, roads, telecom, education])
    db_session.commit()
    return {
        "food": food, "water": water, "sanitation": sanitation, "health": health,
        "shelter": shelter, "energy": energy, "roads": roads, "telecom": telecom, "education": education,
    }


@pytest.fixture()
def admin_user(db_session):
    user = User(
        email="admin@test.example.com", hashed_password=hash_password("adminpass"), role=UserRole.admin
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture()
def admin_token(client, admin_user):
    resp = client.post("/api/auth/login", json={"email": "admin@test.example.com", "password": "adminpass"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture()
def org_user(db_session, seeded_orgs):
    user = User(
        email="water-org@test.example.com",
        hashed_password=hash_password("orgpass"),
        role=UserRole.organization,
        organization_id=seeded_orgs["water"].id,
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture()
def org_token(client, org_user):
    resp = client.post("/api/auth/login", json={"email": "water-org@test.example.com", "password": "orgpass"})
    assert resp.status_code == 200
    return resp.json()["access_token"]
