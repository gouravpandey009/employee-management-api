import unittest
import json
import sys
from app import app, employees_db, users_db, SECRET_KEY
import jwt
from datetime import datetime, timedelta

class EmployeeAPITestCase(unittest.TestCase):
    
    def setUp(self):
        """Set up test client and clear database"""
        self.app = app
        self.client = self.app.test_client()
        self.app.config['TESTING'] = True
        employees_db.clear()
        
        # Generate a valid test token
        self.token = jwt.encode(
            {
                'username': 'admin',
                'exp': datetime.utcnow() + timedelta(hours=24)
            },
            SECRET_KEY,
            algorithm='HS256'
        )
    
    def get_headers(self):
        """Helper to get headers with token"""
        return {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.token}'
        }
    
    # ==================== AUTHENTICATION TESTS ====================
    
    def test_login_success(self):
        """Test successful login"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({'username': 'admin', 'password': 'admin123'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('token', response.get_json())
    
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = self.client.post(
            '/api/auth/login',
            data=json.dumps({'username': 'admin', 'password': 'wrongpassword'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
    
    def test_missing_token(self):
        """Test endpoint without token"""
        response = self.client.get('/api/employees')
        self.assertEqual(response.status_code, 401)
    
    # ==================== EMPLOYEE CREATION TESTS ====================
    
    def test_create_employee_success(self):
        """Test successful employee creation"""
        response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com',
                'department': 'Engineering',
                'role': 'Developer'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertEqual(data['name'], 'John Doe')
        self.assertEqual(data['email'], 'john@example.com')
        self.assertIn('id', data)
        self.assertIn('date_joined', data)
    
    def test_create_employee_missing_name(self):
        """Test employee creation with missing name"""
        response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_employee_missing_email(self):
        """Test employee creation with missing email"""
        response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_employee_invalid_email(self):
        """Test employee creation with invalid email"""
        response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'invalid-email'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_employee_duplicate_email(self):
        """Test employee creation with duplicate email"""
        # Create first employee
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        
        # Try to create with same email
        response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'Jane Doe',
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 400)
    
    # ==================== EMPLOYEE RETRIEVAL TESTS ====================
    
    def test_list_employees_empty(self):
        """Test listing employees when empty"""
        response = self.client.get(
            '/api/employees',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(len(data['employees']), 0)
    
    def test_list_employees_with_data(self):
        """Test listing employees with data"""
        # Create an employee
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        
        # List employees
        response = self.client.get(
            '/api/employees',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(len(data['employees']), 1)
    
    def test_get_single_employee(self):
        """Test getting a single employee"""
        # Create an employee
        create_response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        employee_id = create_response.get_json()['id']
        
        # Get the employee
        response = self.client.get(
            f'/api/employees/{employee_id}',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['name'], 'John Doe')
    
    def test_get_nonexistent_employee(self):
        """Test getting a non-existent employee"""
        response = self.client.get(
            '/api/employees/999',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 404)
    
    # ==================== EMPLOYEE UPDATE TESTS ====================
    
    def test_update_employee(self):
        """Test updating an employee"""
        # Create an employee
        create_response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com',
                'department': 'HR'
            }),
            headers=self.get_headers()
        )
        employee_id = create_response.get_json()['id']
        
        # Update the employee
        response = self.client.put(
            f'/api/employees/{employee_id}',
            data=json.dumps({
                'department': 'Engineering',
                'role': 'Manager'
            }),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['department'], 'Engineering')
        self.assertEqual(data['role'], 'Manager')
    
    def test_update_nonexistent_employee(self):
        """Test updating a non-existent employee"""
        response = self.client.put(
            '/api/employees/999',
            data=json.dumps({'name': 'Test'}),
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 404)
    
    # ==================== EMPLOYEE DELETION TESTS ====================
    
    def test_delete_employee(self):
        """Test deleting an employee"""
        # Create an employee
        create_response = self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com'
            }),
            headers=self.get_headers()
        )
        employee_id = create_response.get_json()['id']
        
        # Delete the employee
        response = self.client.delete(
            f'/api/employees/{employee_id}',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 204)
        
        # Verify deletion
        get_response = self.client.get(
            f'/api/employees/{employee_id}',
            headers=self.get_headers()
        )
        self.assertEqual(get_response.status_code, 404)
    
    def test_delete_nonexistent_employee(self):
        """Test deleting a non-existent employee"""
        response = self.client.delete(
            '/api/employees/999',
            headers=self.get_headers()
        )
        self.assertEqual(response.status_code, 404)
    
    # ==================== FILTERING TESTS ====================
    
    def test_filter_by_department(self):
        """Test filtering employees by department"""
        # Create employees with different departments
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com',
                'department': 'Engineering'
            }),
            headers=self.get_headers()
        )
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'Jane Doe',
                'email': 'jane@example.com',
                'department': 'HR'
            }),
            headers=self.get_headers()
        )
        
        # Filter by Engineering
        response = self.client.get(
            '/api/employees?department=Engineering',
            headers=self.get_headers()
        )
        data = response.get_json()
        self.assertEqual(len(data['employees']), 1)
        self.assertEqual(data['employees'][0]['department'], 'Engineering')
    
    def test_filter_by_role(self):
        """Test filtering employees by role"""
        # Create employees with different roles
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'John Doe',
                'email': 'john@example.com',
                'role': 'Developer'
            }),
            headers=self.get_headers()
        )
        self.client.post(
            '/api/employees',
            data=json.dumps({
                'name': 'Jane Doe',
                'email': 'jane@example.com',
                'role': 'Manager'
            }),
            headers=self.get_headers()
        )
        
        # Filter by Developer
        response = self.client.get(
            '/api/employees?role=Developer',
            headers=self.get_headers()
        )
        data = response.get_json()
        self.assertEqual(len(data['employees']), 1)
        self.assertEqual(data['employees'][0]['role'], 'Developer')
    
    # ==================== PAGINATION TESTS ====================
    
    def test_pagination(self):
        """Test pagination"""
        # Create 15 employees
        for i in range(15):
            self.client.post(
                '/api/employees',
                data=json.dumps({
                    'name': f'Employee {i}',
                    'email': f'employee{i}@example.com'
                }),
                headers=self.get_headers()
            )
        
        # Get first page
        response1 = self.client.get(
            '/api/employees?page=1',
            headers=self.get_headers()
        )
        data1 = response1.get_json()
        self.assertEqual(len(data1['employees']), 10)
        self.assertEqual(data1['page'], 1)
        self.assertEqual(data1['total_pages'], 2)
        
        # Get second page
        response2 = self.client.get(
            '/api/employees?page=2',
            headers=self.get_headers()
        )
        data2 = response2.get_json()
        self.assertEqual(len(data2['employees']), 5)

if __name__ == '__main__':
    unittest.main()
