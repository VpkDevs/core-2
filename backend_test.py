#!/usr/bin/env python3
"""
NEXUS Backend API Testing Suite
Tests all high-priority backend functionality including JWT authentication and CRUD operations
"""

import requests
import json
import sys
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
import uuid
import os

# Configuration
BASE_URL = os.environ.get("NEXUS_API_URL", "http://localhost:8001/api")
TEST_USER_DATA = {
    "username": "nexus_test_user",
    "email": "nexus.test@cyberpunk.com",
    "password": os.environ.get("NEXUS_TEST_PASSWORD", "change-me-test-only")
}

class NEXUSAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.auth_token = None
        self.test_results = {
            "jwt_auth": {"passed": 0, "failed": 0, "details": []},
            "account_crud": {"passed": 0, "failed": 0, "details": []},
            "email_crud": {"passed": 0, "failed": 0, "details": []},
            "trial_crud": {"passed": 0, "failed": 0, "details": []},
            "dashboard_stats": {"passed": 0, "failed": 0, "details": []}
        }
        self.created_resources = {
            "accounts": [],
            "emails": [],
            "trials": []
        }

    def log_result(self, category: str, test_name: str, success: bool, details: str):
        """Log test result"""
        if success:
            self.test_results[category]["passed"] += 1
            status = "✅ PASS"
        else:
            self.test_results[category]["failed"] += 1
            status = "❌ FAIL"
        
        result = f"{status}: {test_name} - {details}"
        self.test_results[category]["details"].append(result)
        print(result)

    def make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, 
                    auth_required: bool = False) -> requests.Response:
        """Make HTTP request with optional authentication"""
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if auth_required and self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method.upper() == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            raise

    def test_jwt_authentication(self):
        """Test JWT Authentication System"""
        print("\n🔐 Testing JWT Authentication System...")
        
        # Test 1: User Registration
        try:
            response = self.make_request("POST", "/register", TEST_USER_DATA)
            if response.status_code == 201 or response.status_code == 200:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    self.auth_token = data["access_token"]
                    self.log_result("jwt_auth", "User Registration", True, 
                                  f"Successfully registered user and received JWT token")
                else:
                    self.log_result("jwt_auth", "User Registration", False, 
                                  f"Missing token in response: {data}")
            elif response.status_code == 400 and "already registered" in response.text:
                # User already exists, try login instead
                self.log_result("jwt_auth", "User Registration", True, 
                              "User already exists (expected for repeated tests)")
            else:
                self.log_result("jwt_auth", "User Registration", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("jwt_auth", "User Registration", False, f"Exception: {str(e)}")

        # Test 2: User Login
        try:
            login_data = {"username": TEST_USER_DATA["username"], "password": TEST_USER_DATA["password"]}
            response = self.make_request("POST", "/login", login_data)
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data and "token_type" in data:
                    self.auth_token = data["access_token"]
                    self.log_result("jwt_auth", "User Login", True, 
                                  f"Successfully logged in and received JWT token")
                else:
                    self.log_result("jwt_auth", "User Login", False, 
                                  f"Missing token in response: {data}")
            else:
                self.log_result("jwt_auth", "User Login", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("jwt_auth", "User Login", False, f"Exception: {str(e)}")

        # Test 3: Protected Route Access
        try:
            response = self.make_request("GET", "/me", auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if "username" in data and data["username"] == TEST_USER_DATA["username"]:
                    self.log_result("jwt_auth", "Protected Route Access", True, 
                                  f"Successfully accessed protected route with JWT")
                else:
                    self.log_result("jwt_auth", "Protected Route Access", False, 
                                  f"Unexpected user data: {data}")
            else:
                self.log_result("jwt_auth", "Protected Route Access", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("jwt_auth", "Protected Route Access", False, f"Exception: {str(e)}")

        # Test 4: Invalid Token Handling
        try:
            old_token = self.auth_token
            self.auth_token = "invalid_token_12345"
            response = self.make_request("GET", "/me", auth_required=True)
            if response.status_code == 401:
                self.log_result("jwt_auth", "Invalid Token Handling", True, 
                              "Correctly rejected invalid token")
            else:
                self.log_result("jwt_auth", "Invalid Token Handling", False, 
                              f"Should have returned 401, got: {response.status_code}")
            self.auth_token = old_token  # Restore valid token
        except Exception as e:
            self.log_result("jwt_auth", "Invalid Token Handling", False, f"Exception: {str(e)}")

    def test_email_crud(self):
        """Test Email Management CRUD Operations"""
        print("\n📧 Testing Email Management CRUD...")
        
        email_data = {
            "email_address": "cyberpunk.trials@nexus.com",
            "provider": "Gmail",
            "purpose": "Trials",
            "is_primary": False,
            "security_status": "Secure",
            "notes": "Used for trial accounts"
        }

        # Test 1: Create Email
        try:
            response = self.make_request("POST", "/emails", email_data, auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and data["email_address"] == email_data["email_address"]:
                    email_id = data["id"]
                    self.created_resources["emails"].append(email_id)
                    self.log_result("email_crud", "Create Email", True, 
                                  f"Successfully created email with ID: {email_id}")
                else:
                    self.log_result("email_crud", "Create Email", False, 
                                  f"Missing ID or incorrect data: {data}")
            else:
                self.log_result("email_crud", "Create Email", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("email_crud", "Create Email", False, f"Exception: {str(e)}")

        # Test 2: Read All Emails
        try:
            response = self.make_request("GET", "/emails", auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    self.log_result("email_crud", "Read All Emails", True, 
                                  f"Successfully retrieved {len(data)} emails")
                else:
                    self.log_result("email_crud", "Read All Emails", True, 
                                  "Successfully retrieved emails (empty list)")
            else:
                self.log_result("email_crud", "Read All Emails", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("email_crud", "Read All Emails", False, f"Exception: {str(e)}")

        # Test 3: Read Specific Email
        if self.created_resources["emails"]:
            try:
                email_id = self.created_resources["emails"][0]
                response = self.make_request("GET", f"/emails/{email_id}", auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["id"] == email_id:
                        self.log_result("email_crud", "Read Specific Email", True, 
                                      f"Successfully retrieved email {email_id}")
                    else:
                        self.log_result("email_crud", "Read Specific Email", False, 
                                      f"ID mismatch: expected {email_id}, got {data.get('id')}")
                else:
                    self.log_result("email_crud", "Read Specific Email", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("email_crud", "Read Specific Email", False, f"Exception: {str(e)}")

        # Test 4: Update Email
        if self.created_resources["emails"]:
            try:
                email_id = self.created_resources["emails"][0]
                update_data = email_data.copy()
                update_data["notes"] = "Updated notes for testing"
                response = self.make_request("PUT", f"/emails/{email_id}", update_data, auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["notes"] == update_data["notes"]:
                        self.log_result("email_crud", "Update Email", True, 
                                      f"Successfully updated email {email_id}")
                    else:
                        self.log_result("email_crud", "Update Email", False, 
                                      f"Update not reflected: {data.get('notes')}")
                else:
                    self.log_result("email_crud", "Update Email", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("email_crud", "Update Email", False, f"Exception: {str(e)}")

        # Test 5: Delete Email
        if self.created_resources["emails"]:
            try:
                email_id = self.created_resources["emails"][0]
                response = self.make_request("DELETE", f"/emails/{email_id}", auth_required=True)
                if response.status_code == 200:
                    self.log_result("email_crud", "Delete Email", True, 
                                  f"Successfully deleted email {email_id}")
                    self.created_resources["emails"].remove(email_id)
                else:
                    self.log_result("email_crud", "Delete Email", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("email_crud", "Delete Email", False, f"Exception: {str(e)}")

    def test_account_crud(self):
        """Test Account Management CRUD Operations"""
        print("\n🏦 Testing Account Management CRUD...")
        
        account_data = {
            "platform_name": "Netflix",
            "platform_url": "https://netflix.com",
            "username": "cyberpunk_user",
            "email_used": "cyberpunk.trials@nexus.com",
            "password": "SecurePass123!",
            "subscription_type": "Paid",
            "monthly_cost": 15.99,
            "platform_category": "Entertainment",
            "notes": "Premium subscription for testing"
        }

        # Test 1: Create Account
        try:
            response = self.make_request("POST", "/accounts", account_data, auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and data["platform_name"] == account_data["platform_name"]:
                    account_id = data["id"]
                    self.created_resources["accounts"].append(account_id)
                    self.log_result("account_crud", "Create Account", True, 
                                  f"Successfully created account with ID: {account_id}")
                else:
                    self.log_result("account_crud", "Create Account", False, 
                                  f"Missing ID or incorrect data: {data}")
            else:
                self.log_result("account_crud", "Create Account", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("account_crud", "Create Account", False, f"Exception: {str(e)}")

        # Test 2: Read All Accounts
        try:
            response = self.make_request("GET", "/accounts", auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("account_crud", "Read All Accounts", True, 
                                  f"Successfully retrieved {len(data)} accounts")
                else:
                    self.log_result("account_crud", "Read All Accounts", False, 
                                  f"Expected list, got: {type(data)}")
            else:
                self.log_result("account_crud", "Read All Accounts", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("account_crud", "Read All Accounts", False, f"Exception: {str(e)}")

        # Test 3: Read Specific Account
        if self.created_resources["accounts"]:
            try:
                account_id = self.created_resources["accounts"][0]
                response = self.make_request("GET", f"/accounts/{account_id}", auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["id"] == account_id:
                        self.log_result("account_crud", "Read Specific Account", True, 
                                      f"Successfully retrieved account {account_id}")
                    else:
                        self.log_result("account_crud", "Read Specific Account", False, 
                                      f"ID mismatch: expected {account_id}, got {data.get('id')}")
                else:
                    self.log_result("account_crud", "Read Specific Account", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("account_crud", "Read Specific Account", False, f"Exception: {str(e)}")

        # Test 4: Update Account
        if self.created_resources["accounts"]:
            try:
                account_id = self.created_resources["accounts"][0]
                update_data = account_data.copy()
                update_data["monthly_cost"] = 19.99
                update_data["notes"] = "Updated pricing for testing"
                response = self.make_request("PUT", f"/accounts/{account_id}", update_data, auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["monthly_cost"] == update_data["monthly_cost"]:
                        self.log_result("account_crud", "Update Account", True, 
                                      f"Successfully updated account {account_id}")
                    else:
                        self.log_result("account_crud", "Update Account", False, 
                                      f"Update not reflected: {data.get('monthly_cost')}")
                else:
                    self.log_result("account_crud", "Update Account", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("account_crud", "Update Account", False, f"Exception: {str(e)}")

        # Test 5: Delete Account
        if self.created_resources["accounts"]:
            try:
                account_id = self.created_resources["accounts"][0]
                response = self.make_request("DELETE", f"/accounts/{account_id}", auth_required=True)
                if response.status_code == 200:
                    self.log_result("account_crud", "Delete Account", True, 
                                  f"Successfully deleted account {account_id}")
                    self.created_resources["accounts"].remove(account_id)
                else:
                    self.log_result("account_crud", "Delete Account", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("account_crud", "Delete Account", False, f"Exception: {str(e)}")

    def test_trial_crud(self):
        """Test Trial Tracking CRUD Operations"""
        print("\n🧪 Testing Trial Tracking CRUD...")
        
        trial_data = {
            "platform": "Spotify Premium",
            "email_used": "cyberpunk.trials@nexus.com",
            "trial_type": "Premium",
            "start_date": datetime.now(timezone.utc).isoformat(),
            "end_date": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
            "trial_length_days": 30,
            "price_after_trial": 9.99,
            "is_cancelled": False
        }

        # Test 1: Create Trial
        try:
            response = self.make_request("POST", "/trials", trial_data, auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and data["platform"] == trial_data["platform"]:
                    trial_id = data["id"]
                    self.created_resources["trials"].append(trial_id)
                    self.log_result("trial_crud", "Create Trial", True, 
                                  f"Successfully created trial with ID: {trial_id}")
                else:
                    self.log_result("trial_crud", "Create Trial", False, 
                                  f"Missing ID or incorrect data: {data}")
            else:
                self.log_result("trial_crud", "Create Trial", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("trial_crud", "Create Trial", False, f"Exception: {str(e)}")

        # Test 2: Read All Trials
        try:
            response = self.make_request("GET", "/trials", auth_required=True)
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_result("trial_crud", "Read All Trials", True, 
                                  f"Successfully retrieved {len(data)} trials")
                else:
                    self.log_result("trial_crud", "Read All Trials", False, 
                                  f"Expected list, got: {type(data)}")
            else:
                self.log_result("trial_crud", "Read All Trials", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("trial_crud", "Read All Trials", False, f"Exception: {str(e)}")

        # Test 3: Read Specific Trial
        if self.created_resources["trials"]:
            try:
                trial_id = self.created_resources["trials"][0]
                response = self.make_request("GET", f"/trials/{trial_id}", auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["id"] == trial_id:
                        self.log_result("trial_crud", "Read Specific Trial", True, 
                                      f"Successfully retrieved trial {trial_id}")
                    else:
                        self.log_result("trial_crud", "Read Specific Trial", False, 
                                      f"ID mismatch: expected {trial_id}, got {data.get('id')}")
                else:
                    self.log_result("trial_crud", "Read Specific Trial", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("trial_crud", "Read Specific Trial", False, f"Exception: {str(e)}")

        # Test 4: Update Trial
        if self.created_resources["trials"]:
            try:
                trial_id = self.created_resources["trials"][0]
                update_data = trial_data.copy()
                update_data["is_cancelled"] = True
                response = self.make_request("PUT", f"/trials/{trial_id}", update_data, auth_required=True)
                if response.status_code == 200:
                    data = response.json()
                    if data["is_cancelled"] == update_data["is_cancelled"]:
                        self.log_result("trial_crud", "Update Trial", True, 
                                      f"Successfully updated trial {trial_id}")
                    else:
                        self.log_result("trial_crud", "Update Trial", False, 
                                      f"Update not reflected: {data.get('is_cancelled')}")
                else:
                    self.log_result("trial_crud", "Update Trial", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("trial_crud", "Update Trial", False, f"Exception: {str(e)}")

        # Test 5: Delete Trial
        if self.created_resources["trials"]:
            try:
                trial_id = self.created_resources["trials"][0]
                response = self.make_request("DELETE", f"/trials/{trial_id}", auth_required=True)
                if response.status_code == 200:
                    self.log_result("trial_crud", "Delete Trial", True, 
                                  f"Successfully deleted trial {trial_id}")
                    self.created_resources["trials"].remove(trial_id)
                else:
                    self.log_result("trial_crud", "Delete Trial", False, 
                                  f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_result("trial_crud", "Delete Trial", False, f"Exception: {str(e)}")

    def test_dashboard_stats(self):
        """Test Dashboard Statistics API"""
        print("\n📊 Testing Dashboard Statistics API...")
        
        # Test 1: Get Dashboard Stats
        try:
            response = self.make_request("GET", "/dashboard/stats", auth_required=True)
            if response.status_code == 200:
                data = response.json()
                required_fields = ["total_accounts", "monthly_spend", "active_trials", "security_score"]
                if all(field in data for field in required_fields):
                    self.log_result("dashboard_stats", "Get Dashboard Stats", True, 
                                  f"Successfully retrieved dashboard stats: {data}")
                else:
                    missing_fields = [field for field in required_fields if field not in data]
                    self.log_result("dashboard_stats", "Get Dashboard Stats", False, 
                                  f"Missing required fields: {missing_fields}")
            else:
                self.log_result("dashboard_stats", "Get Dashboard Stats", False, 
                              f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("dashboard_stats", "Get Dashboard Stats", False, f"Exception: {str(e)}")

    def cleanup_resources(self):
        """Clean up any remaining test resources"""
        print("\n🧹 Cleaning up test resources...")
        
        # Clean up remaining accounts
        for account_id in self.created_resources["accounts"][:]:
            try:
                response = self.make_request("DELETE", f"/accounts/{account_id}", auth_required=True)
                if response.status_code == 200:
                    self.created_resources["accounts"].remove(account_id)
                    print(f"✅ Cleaned up account {account_id}")
            except Exception as e:
                print(f"❌ Failed to clean up account {account_id}: {e}")

        # Clean up remaining emails
        for email_id in self.created_resources["emails"][:]:
            try:
                response = self.make_request("DELETE", f"/emails/{email_id}", auth_required=True)
                if response.status_code == 200:
                    self.created_resources["emails"].remove(email_id)
                    print(f"✅ Cleaned up email {email_id}")
            except Exception as e:
                print(f"❌ Failed to clean up email {email_id}: {e}")

        # Clean up remaining trials
        for trial_id in self.created_resources["trials"][:]:
            try:
                response = self.make_request("DELETE", f"/trials/{trial_id}", auth_required=True)
                if response.status_code == 200:
                    self.created_resources["trials"].remove(trial_id)
                    print(f"✅ Cleaned up trial {trial_id}")
            except Exception as e:
                print(f"❌ Failed to clean up trial {trial_id}: {e}")

    def print_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "="*80)
        print("🎯 NEXUS BACKEND API TEST SUMMARY")
        print("="*80)
        
        total_passed = 0
        total_failed = 0
        
        for category, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            category_name = category.replace("_", " ").title()
            print(f"\n📋 {category_name}:")
            print(f"   ✅ Passed: {passed}")
            print(f"   ❌ Failed: {failed}")
            
            if results["details"]:
                for detail in results["details"]:
                    print(f"   {detail}")
        
        print(f"\n🏆 OVERALL RESULTS:")
        print(f"   ✅ Total Passed: {total_passed}")
        print(f"   ❌ Total Failed: {total_failed}")
        print(f"   📊 Success Rate: {(total_passed/(total_passed+total_failed)*100):.1f}%" if (total_passed+total_failed) > 0 else "N/A")
        
        if total_failed == 0:
            print("\n🎉 ALL TESTS PASSED! NEXUS Backend API is working perfectly!")
        else:
            print(f"\n⚠️  {total_failed} test(s) failed. Please review the details above.")
        
        print("="*80)

    def run_all_tests(self):
        """Run all backend API tests in priority order"""
        print("🚀 Starting NEXUS Backend API Testing Suite...")
        print(f"🌐 Testing against: {self.base_url}")
        
        try:
            # Test in priority order as specified
            self.test_jwt_authentication()
            self.test_email_crud()
            self.test_account_crud()
            self.test_trial_crud()
            self.test_dashboard_stats()
            
            # Clean up test resources
            self.cleanup_resources()
            
            # Print comprehensive summary
            self.print_summary()
            
        except Exception as e:
            print(f"\n💥 Critical error during testing: {e}")
            self.cleanup_resources()
            return False
        
        return self.test_results

if __name__ == "__main__":
    tester = NEXUSAPITester()
    results = tester.run_all_tests()
    
    # Exit with appropriate code
    total_failed = sum(category["failed"] for category in results.values())
    sys.exit(0 if total_failed == 0 else 1)