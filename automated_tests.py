
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"

duplicate_email = f"duplicate.{uuid.uuid4().hex[:8]}@example.com"

test_cases = [
    {
        "name": "Valid customer registration",
        "data": {
            "customer_name": "Automation Test",
            "email": f"automation.{uuid.uuid4().hex[:8]}@example.com",
            "phone": "9876543210"
        },
        "expected_status": 200,
        "expected_response": "New Customer"
    },
    {
        "name": "Empty customer name",
        "data": {
            "customer_name": "",
            "email": f"empty.{uuid.uuid4().hex[:8]}@example.com",
            "phone": "9876543210"
        },
        "expected_status": 400,
        "expected_response": "Customer name cannot be empty."
    },
    {
        "name": "Invalid phone number",
        "data": {
            "customer_name": "Phone Test",
            "email": f"phone.{uuid.uuid4().hex[:8]}@example.com",
            "phone": "1234567890"
        },
        "expected_status": 400,
        "expected_response": "Phone number must be exactly 10 digits and start with 6, 7, 8, or 9."
    },
    {
        "name": "Invalid email address",
        "data": {
            "customer_name": "Email Test",
            "email": "not-an-email",
            "phone": "9876543210"
        },
        "expected_status": 400,
        "expected_response": "Invalid email address."
    },
    {
        "name": "Duplicate email registration",
        "data": {
            "customer_name": "Duplicate Test",
            "email": duplicate_email,
            "phone": "9876543210"
        },
        "expected_status": 200,
        "expected_response": "Existing Customer",
        "duplicate_test": True
    }
       
]

passed = 0
failed = 0

print("\n========== FLOWPROOF AUTOMATED TESTS ==========\n")

for test in test_cases:
    try:
        if test.get("duplicate_test"):
            first_response = requests.post(
                f"{BASE_URL}/register-customer",
                json=test["data"],
                timeout=10
            )

            first_data = first_response.json()

            first_passed = (
                first_response.status_code == 200
                and first_data.get("registration_status") == "New Customer"
            )

            response = requests.post(
                f"{BASE_URL}/register-customer",
                json=test["data"],
                timeout=10
            )

            response_data = response.json()

            actual_status = response.status_code
            actual_response = response_data.get("registration_status")

            test_passed = first_passed and (
                actual_status == test["expected_status"]
                and actual_response == test["expected_response"]
            )

        else:
            response = requests.post(
                f"{BASE_URL}/register-customer",
                json=test["data"],
                timeout=10
            )

            actual_status = response.status_code

            try:
                response_data = response.json()
            except ValueError:
                response_data = {}

            if actual_status == 200:
                actual_response = response_data.get("registration_status")
            else:
                actual_response = response_data.get("detail")

            test_passed = (
                actual_status == test["expected_status"]
                and actual_response == test["expected_response"]
            )

        if test_passed:
            print(f"PASS: {test['name']}")
            passed += 1
        else:
            print(f"FAIL: {test['name']}")
            print("Expected status:", test["expected_status"])
            print("Actual status:", actual_status)
            print("Expected response:", test["expected_response"])
            print("Actual response:", actual_response)
            failed += 1

        history_response = requests.post(
            f"{BASE_URL}/test-workflow",
            json={
                "workflow_name": test["name"],
                "expected_output": {
                    "status": test["expected_status"],
                    "response": test["expected_response"]
                },
                "actual_output": {
                    "status": actual_status,
                    "response": actual_response
                }
            },
            timeout=10
        )

        if history_response.status_code != 200:
            print("WARNING: Test history could not be saved.")

    except requests.RequestException as error:
        print(f"ERROR: {test['name']}")
        print("Details:", error)
        failed += 1

print("\n========== AUTOMATED TEST REPORT ==========")
print("Total Tests:", len(test_cases))
print("Passed:", passed)
print("Failed:", failed)

if failed == 0:
    print("\nAll automated tests completed successfully!")
else:
    print("\nSome automated tests need attention.")
