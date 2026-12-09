
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import SessionLocal
from app.models.department import Department
from app.models.user import User
import uuid

def check_and_create_department():
    """Check if department exists, if not create it"""
    db = SessionLocal()
    try:
        # The department ID from the error
        department_id = "34a5e0dd-1467-48cf-985a-45c08225cdfa"

        # Check if department exists
        department = db.query(Department).filter(Department.id == department_id).first()

        if department:
            print(f"✓ Department already exists:")
            print(f"  ID: {department.id}")
            print(f"  Name: {department.department_name}")
            print(f"  Code: {department.department_code}")
            print(f"  Admin ID: {department.admin_id}")
        else:
            print(f"✗ Department not found. Creating department with ID: {department_id}")

            # Create the department with the specific ID
            new_department = Department(
                id=uuid.UUID(department_id),
                department_name="Test Department",
                department_code="TEST-DEPT-001",
                admin_id=None,
                address="Test Address",
                city="Test City",
                state="Test State",
                country="Test Country",
                contact_person="Test Contact",
                contact_email="test@department.com",
                contact_phone="1234567890",
                status="active"
            )

            db.add(new_department)
            db.commit()
            db.refresh(new_department)

            print(f"✓ Department created successfully:")
            print(f"  ID: {new_department.id}")
            print(f"  Name: {new_department.department_name}")
            print(f"  Code: {new_department.department_code}")

        # Check if there are any users without department
        users_without_dept = db.query(User).filter(User.department_id.is_(None)).all()
        if users_without_dept:
            print(f"\n✓ Found {len(users_without_dept)} users without department:")
            for user in users_without_dept:
                print(f"  - {user.email} (ID: {user.id}, Type: {user.user_type})")

            # Ask if we should update the first user
            if users_without_dept and input("\nDo you want to assign the first user to this department? (y/n): ").lower() == 'y':
                user = users_without_dept[0]
                user.department_id = uuid.UUID(department_id)
                db.commit()
                print(f"✓ User {user.email} has been assigned to the department")
        else:
            print(f"\n✓ All users have departments assigned")

        # List all departments
        print(f"\n✓ All departments in database:")
        all_departments = db.query(Department).all()
        for dept in all_departments:
            print(f"  - {dept.department_name} (ID: {dept.id}, Code: {dept.department_code})")

    except Exception as e:
        print(f"✗ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    check_and_create_department()
