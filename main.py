
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Any
from datetime import datetime, timezone
import sqlite3
import json
import os
import re

app = FastAPI(
    title="FlowProof AI",
    description="AI Workflow Testing and Reliability Platform",
    version="0.4.0"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "flowproof.db")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS test_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workflow_name TEXT NOT NULL,
                test_status TEXT NOT NULL,
                expected_output TEXT,
                actual_output TEXT,
                message TEXT,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                created_at TEXT NOT NULL
            )
        """)


create_database()


# DATA MODELS

class WorkflowTest(BaseModel):
    workflow_name: str
    expected_output: Any
    actual_output: Any


class RegressionTest(BaseModel):
    workflow_name: str
    actual_output: Any


class CustomerRegistration(BaseModel):
    customer_name: str
    email: str
    phone: str | int | None = None

def validate_email_address(email: str) -> bool:
    email_pattern = (
        r"^[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )
    return re.fullmatch(email_pattern, email) is not None


# HOME

@app.get("/")
def home():
    file_path = os.path.join(BASE_DIR, "static", "index.html")

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="Dashboard file static/index.html not found"
        )

    return FileResponse(file_path)


# HEALTH CHECK

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "FlowProof AI"
    }


# CUSTOMER REGISTRATION


@app.post("/register-customer")
def register_customer(customer: CustomerRegistration):

    email = customer.email.strip().lower()

    customer_name = customer.customer_name.strip()

   
    # Validate customer name
    if not customer_name:
        raise HTTPException(
            status_code=400,
            detail="Customer name cannot be empty."
        )

    # Validate email address
    if not validate_email_address(email):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address."
        )

    # Validate phone number
    phone = str(customer.phone).strip() if customer.phone is not None else ""

    if phone and (
        not phone.isdigit()
        or len(phone) != 10
        or phone[0] not in "6789"
    ):
        raise HTTPException(
            status_code=400,
            detail="Phone number must be exactly 10 digits and start with 6, 7, 8, or 9."
        )

    connection = get_connection()

    try:
        existing = connection.execute(
            "SELECT id FROM customers WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            return {
                "registration_status": "Existing Customer",
                "customer_id": existing["id"],
                "message": "Customer is already registered."
            }

        created_at = datetime.now(timezone.utc).isoformat()

        cursor = connection.execute(
            """
            INSERT INTO customers (
                customer_name,
                email,
                phone,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                customer_name,
                email,
                phone,
                created_at
            )
        )

        connection.commit()

        return {
            "registration_status": "New Customer",
            "customer_id": cursor.lastrowid,
            "customer_name": customer_name,
            "email": email,
            "message": "Customer registered successfully."
        }

    finally:
        connection.close()


# WORKFLOW TESTING

@app.post("/test-workflow")
def test_workflow(test: WorkflowTest):

    passed = test.expected_output == test.actual_output

    if passed:
        status = "PASS"
        message = "PASS: Actual output matches expected output."
    else:
        status = "FAIL"
        message = (
            "FAIL: Expected output: "
            + str(test.expected_output)
            + " | Actual output: "
            + str(test.actual_output)
        )

    created_at = datetime.now(timezone.utc).isoformat()

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO test_history (
                    workflow_name,
                    test_status,
                    expected_output,
                    actual_output,
                    message,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    test.workflow_name,
                    status,
                    json.dumps(test.expected_output),
                    json.dumps(test.actual_output),
                    message,
                    created_at
                )
            )

            test_id = cursor.lastrowid

    except sqlite3.Error as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {error}"
        )

    return {
        "test_id": test_id,
        "workflow": test.workflow_name,
        "test_status": status,
        "expected_output": test.expected_output,
        "actual_output": test.actual_output,
        "message": message,
        "created_at": created_at
    }


# TEST HISTORY

@app.get("/test-history")
def get_test_history(
    limit: int = Query(default=50, ge=1, le=100)
):
    try:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT * FROM test_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            ).fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row["id"],
                "workflow_name": row["workflow_name"],
                "test_status": row["test_status"],
                "expected_output": json.loads(row["expected_output"]),
                "actual_output": json.loads(row["actual_output"]),
                "message": row["message"],
                "created_at": row["created_at"]
            })

        return {
            "total_returned": len(history),
            "history": history
        }

    except (sqlite3.Error, json.JSONDecodeError) as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve history: {error}"
        )


# WORKFLOW DASHBOARD STATISTICS

@app.get("/dashboard-stats")
def dashboard_stats():

    conn = get_connection()

    try:
        total_tests = conn.execute(
            "SELECT COUNT(*) FROM test_history"
        ).fetchone()[0]

        passed_tests = conn.execute(
            "SELECT COUNT(*) FROM test_history WHERE test_status = 'PASS'"
        ).fetchone()[0]

        failed_tests = conn.execute(
            "SELECT COUNT(*) FROM test_history WHERE test_status = 'FAIL'"
        ).fetchone()[0]

        success_rate = (
            round((passed_tests / total_tests) * 100, 2)
            if total_tests > 0 else 0.0
        )

        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": success_rate,
            "service": "FlowProof AI"
        }

    finally:
        conn.close()


# CUSTOMER LIST

@app.get("/customers")
def get_customers():

    conn = get_connection()

    try:
        customers = conn.execute(
            "SELECT * FROM customers ORDER BY id DESC"
        ).fetchall()

        return {
            "total_customers": len(customers),
            "customers": [dict(customer) for customer in customers]
        }

    finally:
        conn.close()


# CUSTOMER STATISTICS

@app.get("/customer-stats")
def customer_stats():

    conn = get_connection()

    try:
        total_customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        latest_customer = conn.execute(
            """
            SELECT customer_name, email, created_at
            FROM customers
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

        return {
            "total_customers": total_customers,
            "latest_customer": (
                dict(latest_customer)
                if latest_customer else None
            ),
            "service": "FlowProof AI"
        }

    finally:
        conn.close()

@app.get("/search-customers")
def search_customers(search: str = Query(..., min_length=1)):

    conn = get_connection()

    try:
        search_term = f"%{search.strip()}%"

        customers = conn.execute(
            """
            SELECT * FROM customers
            WHERE customer_name LIKE ?
            OR email LIKE ?
            ORDER BY id DESC
            """,
            (search_term, search_term)
        ).fetchall()

        return {
            "search_query": search,
            "total_results": len(customers),
            "customers": [dict(customer) for customer in customers]
        }

    finally:
        conn.close()


@app.delete("/customers/{customer_id}")
def delete_customer(customer_id: int):

    conn = get_connection()

    try:
        customer = conn.execute(
            "SELECT * FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found."
            )

        conn.execute(
            "DELETE FROM customers WHERE id = ?",
            (customer_id,)
        )

        conn.commit()

        return {
            "message": "Customer deleted successfully.",
            "deleted_customer_id": customer_id,
            "customer_name": customer["customer_name"]
        }

    finally:
        conn.close()

@app.put("/customers/{customer_id}")
def update_customer(
    customer_id: int,
    customer: CustomerRegistration
):

    conn = get_connection()

    try:
        existing = conn.execute(
            "SELECT id FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found."
            )

        email = customer.email.strip().lower()
        customer_name = customer.customer_name.strip()

        if not customer_name:
            raise HTTPException(
                status_code=400,
                detail="Customer name cannot be empty."
            )

        duplicate = conn.execute(
            "SELECT id FROM customers WHERE email = ? AND id != ?",
            (email, customer_id)
        ).fetchone()

        if duplicate:
            raise HTTPException(
                status_code=409,
                detail="Email already belongs to another customer."
            )

        conn.execute(
            """
            UPDATE customers
            SET customer_name = ?, email = ?, phone = ?
            WHERE id = ?
            """,
            (
                customer_name,
                email,
                str(customer.phone) if customer.phone is not None else "",
                customer_id
            )
        )

        conn.commit()

        return {
            "message": "Customer updated successfully.",
            "customer_id": customer_id,
            "customer_name": customer_name,
            "email": email
        }

    finally:
        conn.close()


# FAILURE ANALYSIS

@app.post("/analyze-failure")
def analyze_failure(test: WorkflowTest):

    expected = test.expected_output
    actual = test.actual_output

    if expected == actual:
        return {
            "status": "PASS",
            "analysis": "Expected and actual outputs match.",
            "differences": [],
            "suggestion": "No correction required."
        }

    differences = []

    if isinstance(expected, dict) and isinstance(actual, dict):

        for key in expected:
            if key not in actual:
                differences.append({
                    "field": key,
                    "expected": expected[key],
                    "actual": "Missing field"
                })

            elif expected[key] != actual[key]:
                differences.append({
                    "field": key,
                    "expected": expected[key],
                    "actual": actual[key]
                })

        for key in actual:
            if key not in expected:
                differences.append({
                    "field": key,
                    "expected": "Not expected",
                    "actual": actual[key]
                })

    else:
        differences.append({
            "field": "output",
            "expected": expected,
            "actual": actual
        })

    return {
        "status": "FAIL",
        "workflow": test.workflow_name,
        "analysis": "Output differences detected.",
        "differences": differences,
        "suggestion": (
            "Check the workflow step, input data, "
            "field mapping and API response."
        ),
        "service": "FlowProof AI"
    }


# REGRESSION TESTING

@app.post("/regression-test")
def regression_test(test: RegressionTest):

    try:
        with get_connection() as connection:
            previous = connection.execute(
                """
                SELECT expected_output
                FROM test_history
                WHERE workflow_name = ?
                AND test_status = 'PASS'
                ORDER BY id DESC
                LIMIT 1
                """,
                (test.workflow_name,)
            ).fetchone()

        if previous is None:
            raise HTTPException(
                status_code=404,
                detail="No previous successful test found for this workflow."
            )

        expected = json.loads(previous["expected_output"])
        passed = expected == test.actual_output

        return {
            "workflow": test.workflow_name,
            "regression_status": (
                "PASS" if passed else "REGRESSION DETECTED"
            ),
            "previous_expected_output": expected,
            "new_actual_output": test.actual_output,
            "message": (
                "No regression detected."
                if passed
                else "Previously successful workflow output has changed."
            ),
            "service": "FlowProof AI"
        }

    except sqlite3.Error as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {error}"
        )
