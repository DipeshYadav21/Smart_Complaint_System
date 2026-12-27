import sys
from pathlib import Path
import os
import uuid
from dotenv import load_dotenv
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

load_dotenv()

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

print("ADMIN EMAIL LOADED:", os.getenv("admin_email") is not None)
print("ADMIN PASSWORD LOADED:", os.getenv("admin_password") is not None)

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")

    assert response.status_code == 200


def test_login_invalid_credentials():
    response = client.post(
        "/login/",
        json={
            "email": "wrong@example.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["message"] == "Invalid email or password"

login_response = client.post(
    "/login/",
    json={
        "email": os.getenv("admin_email"),
        "password": os.getenv("admin_password")
    }
)

print("LOGIN STATUS:", login_response.status_code)
print("LOGIN BODY:", login_response.json())

def test_login_success():
    response = client.post(
        "/login/",
        json={
            "email": os.getenv("user_email"),
            "password": os.getenv("user_password")
        }
    )

    print(response.json())

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert "access_token" in response.json()


def test_register_student():
    response = client.post(
        "/register/",
        json={
            "name": "Test Student",
            "email": "pytest3_student@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Student registered successfully"
    assert "user_id" in response.json()


def test_register_duplicate_email():
    response = client.post(
        "/register/",
        json={
            "name": "Test Student",
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_create_complaint_without_token():
    response = client.post(
        "/create/",
        json={
            "title": "WiFi Issue",
            "description": "Internet is not working",
            "category": "IT"
        }
    )

    assert response.status_code == 401


def test_create_complaint_invalid_token():
    response = client.post(
        "/create/",
        headers={
            "Authorization": "Bearer invalid_token"
        },
        json={
            "title": "WiFi Issue",
            "description": "Internet is not working",
            "category": "IT"
        }
    )

    assert response.status_code == 401


def test_create_complaint_with_valid_token():
    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/create/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "WiFi Issue",
            "description": "Internet is not working",
            "category": "Technical"
        }
    )
    print(response.json())
    print("STATUS:", response.status_code)
    print("ERROR DETAILS:", response.json())


    assert response.status_code == 200
    assert response.json()["message"] == "Complaint Created Successfully"
    assert "complaint_id" in response.json()



def test_get_my_complaints():
    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/mycomplaints",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert "complaints" in response.json()
    assert "total_records" in response.json()



def test_student_cannot_access_viewall():
    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/viewall",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_admin_can_access_viewall():
    login_response = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/viewall",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert "complaints" in response.json()
    assert "total_records" in response.json()



def test_student_cannot_view_other_complaint():
    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/viewcomplaints/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 404



def test_student_can_view_own_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/create/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "My WiFi Issue",
            "description": "Internet is not working",
            "category": "Technical"
        }
    )

    complaint_id = create_response.json()["complaint_id"]

    response = client.get(
        f"/viewcomplaints/{complaint_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["id"] == complaint_id



def test_student_can_update_own_pending_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/create/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Old WiFi Issue",
            "description": "Old description",
            "category": "Technical"
        }
    )

    complaint_id = create_response.json()["complaint_id"]

    update_response = client.put(
        f"/editcpmplaints/{complaint_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Updated WiFi Issue",
            "description": "Updated description",
            "category": "Academic"
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["message"] == "Complaint Updated Successfully"


def test_student_cannot_update_other_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.put(
        "/editcpmplaints/1",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Trying to update",
            "description": "Unauthorized update",
            "category": "Technical"
        }
    )

    assert response.status_code == 404



def test_student_cannot_update_resolved_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/create/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "WiFi Issue",
            "description": "Internet problem",
            "category": "Technical"
        }
    )

    complaint_id = create_response.json()["complaint_id"]

    # Change status to Resolved using admin
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    admin_token = admin_login.json()["access_token"]

    client.put(
        f"/complaints/{complaint_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "Resolved"}
    )

    # Student tries to edit the resolved complaint
    response = client.put(
        f"/editcpmplaints/{complaint_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Updated WiFi Issue",
            "description": "Updated description",
            "category": "Academic"
        }
    )

    assert response.status_code == 400
    assert response.json()["message"] == "Only Pending Complaint can be edited"


def test_student_can_delete_own_pending_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/create/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Delete Test Complaint",
            "description": "Testing delete functionality",
            "category": "Technical"
        }
    )

    complaint_id = create_response.json()["complaint_id"]

    delete_response = client.delete(
        f"/student/complaints/{complaint_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Your complaint deleted successfully"
    assert delete_response.json()["complaint_id"] == complaint_id


def test_student_cannot_delete_other_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    response = client.delete(
        "/student/complaints/1",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404



def test_student_cannot_delete_resolved_complaint():

    login_response = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/create/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Delete Restriction Test",
            "description": "Testing resolved complaint deletion",
            "category": "Technical"
        }
    )

    complaint_id = create_response.json()["complaint_id"]

    # Login as admin
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Admin changes status to Resolved
    status_response = client.put(
        f"/complaints/{complaint_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "Resolved"}
    )

    assert status_response.status_code == 200

    # Student tries to delete the resolved complaint
    response = client.delete(
        f"/student/complaints/{complaint_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only Pending complaints can be deleted"


def test_admin_can_update_complaint_status():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200

    student_token = student_login.json()["access_token"]

    # Step 2: Student creates a complaint
    create_response = client.post(
        "/create/",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "title": "Status Update Test",
            "description": "Testing admin status update",
            "category": "Technical"
        }
    )

    assert create_response.status_code == 200

    complaint_id = create_response.json()["complaint_id"]

    # Step 3: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200

    admin_token = admin_login.json()["access_token"]

    # Step 4: Admin updates complaint status
    status_value = "In Progress"

    print("SENDING STATUS:", repr(status_value))

    response = client.put(
        f"/complaints/{complaint_id}/status",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "status": status_value
        }
    )

    print("RESPONSE STATUS:", response.status_code)
    print("RESPONSE BODY:", response.json())

    # Step 5: Assertions
    assert response.status_code == 200
    assert response.json()["message"] == "Status Updated Successfully"


def test_student_cannot_update_complaint_status():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200
    student_token = student_login.json()["access_token"]

    # Step 2: Student creates complaint
    create_response = client.post(
        "/create/",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "title": "Student Status Test",
            "description": "Testing student permission",
            "category": "Technical"
        }
    )

    assert create_response.status_code == 200
    complaint_id = create_response.json()["complaint_id"]

    # Step 3: Student tries to update status
    response = client.put(
        f"/complaints/{complaint_id}/status",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "status": "Resolved"
        }
    )

    # Step 4: Verify authorization
    assert response.status_code == 403


def test_admin_can_delete_any_complaint():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200
    student_token = student_login.json()["access_token"]

    # Step 2: Student creates complaint
    create_response = client.post(
        "/create/",
        headers={
            "Authorization": f"Bearer {student_token}"
        },
        json={
            "title": "Admin Delete Test",
            "description": "Testing admin delete permission",
            "category": "Technical"
        }
    )

    assert create_response.status_code == 200
    complaint_id = create_response.json()["complaint_id"]

    # Step 3: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 4: Admin deletes complaint
    response = client.delete(
        f"/admin/complaints/{complaint_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 5: Verify deletion
    assert response.status_code == 200
    assert response.json()["complaint_id"] == complaint_id



def test_student_cannot_access_admin_delete_api():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200
    student_token = student_login.json()["access_token"]

    # Step 2: Student tries admin delete API
    response = client.delete(
        "/admin/complaints/1",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    # Step 3: Verify authorization
    assert response.status_code == 403


def test_admin_can_filter_complaints_by_category():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Filter complaints
    response = client.get(
        "/viewcomplaintsCategory/?category=Technical",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    complaints = response.json()["complaints"]

    for complaint in complaints:
        assert complaint["category"] == "Technical"



def test_admin_can_filter_complaints_by_status():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Filter complaints by status
    response = client.get(
        "/viewcomplaintsCategory/?status=Pending",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    complaints = response.json()["complaints"]

    for complaint in complaints:
        assert complaint["status"] == "Pending"



def test_student_can_filter_own_complaints_by_category():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200
    student_token = student_login.json()["access_token"]

    # Step 2: Filter by category
    response = client.get(
        "/viewcomplaintsCategory/?category=Technical",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    complaints = response.json()["complaints"]

    for complaint in complaints:
        assert complaint["category"] == "Technical"



def test_student_can_filter_own_complaints_by_status():

    # Step 1: Student login
    student_login = client.post(
        "/login/",
        json={
            "email": "pytest_student@example.com",
            "password": "Test@12345"
        }
    )

    assert student_login.status_code == 200
    student_token = student_login.json()["access_token"]

    # Step 2: Filter by status
    response = client.get(
        "/viewcomplaintsCategory/?status=Pending",
        headers={
            "Authorization": f"Bearer {student_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    complaints = response.json()["complaints"]

    for complaint in complaints:
        assert complaint["status"] == "Pending"



def test_admin_complaints_first_page():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Request first page
    response = client.get(
        "/viewcomplaintsCategory/?page=1&limit=5",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 1
    assert data["limit"] == 5
    assert len(data["complaints"]) <= 5



def test_admin_complaints_second_page():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Request second page
    response = client.get(
        "/viewcomplaintsCategory/?page=2&limit=5",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 2
    assert data["limit"] == 5
    assert len(data["complaints"]) <= 5


def test_admin_complaints_invalid_page():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
             "password":  os.getenv("admin_password")
            
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Request an unavailable page
    response = client.get(
        "/viewcomplaintsCategory/?page=999&limit=5",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 404


def test_admin_complaints_empty_result():

    admin_login = client.post(
        "/login/",
        json={
            "email":    os.getenv("admin_email"),
             "password": os.getenv("admin_password")
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    response = client.get(
        "/viewcomplaintsCategory/?category=Other",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["complaints"] == []
    assert data["total_records"] == 0



def test_admin_invalid_category_filter():

    # Step 1: Admin login
    admin_login = client.post(
        "/login/",
        json={
            "email": os.getenv("admin_email"),
            "password": os.getenv("admin_password")
             
        }
    )

    assert admin_login.status_code == 200
    admin_token = admin_login.json()["access_token"]

    # Step 2: Invalid category filter
    response = client.get(
        "/viewcomplaintsCategory/?category=InvalidCategory",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    # Step 3: Verify response
    assert response.status_code == 200

    data = response.json()

    assert data["complaints"] == []
    assert data["total_records"] == 0
    assert data["total_pages"] == 0
    