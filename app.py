from flask import Flask, request, jsonify
from flask_restful import Api, Resource
import jwt
import json
from datetime import datetime, timedelta
from functools import wraps
import re
import os

# Initialize Flask app
app = Flask(__name__)
api = Api(app)

# Secret key for JWT (use environment variable in production)
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')

# In-memory database (for this project)
employees_db = []
users_db = [
    {
        'username': 'admin',
        'password': 'admin123'  # In production, this should be hashed!
    }
]

# ==================== HELPER FUNCTIONS ====================

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def email_exists(email, exclude_id=None):
    """Check if email already exists"""
    for emp in employees_db:
        if emp['email'] == email and emp['id'] != exclude_id:
            return True
    return False

def token_required(f):
    """Decorator to check if token is provided and valid"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Check for token in headers
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return {'message': 'Invalid token format'}, 401
        
        if not token:
            return {'message': 'Token is missing!'}, 401
        
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            current_user = data['username']
        except jwt.ExpiredSignatureError:
            return {'message': 'Token has expired!'}, 401
        except jwt.InvalidTokenError:
            return {'message': 'Token is invalid!'}, 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# ==================== AUTHENTICATION ENDPOINT ====================

class Login(Resource):
    def post(self):
        """Get JWT token for authentication"""
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return {'message': 'Username and password are required!'}, 400
        
        # Check credentials
        for user in users_db:
            if user['username'] == data['username'] and user['password'] == data['password']:
                # Create JWT token
                token = jwt.encode(
                    {
                        'username': user['username'],
                        'exp': datetime.utcnow() + timedelta(hours=24)
                    },
                    SECRET_KEY,
                    algorithm='HS256'
                )
                return {'token': token, 'message': 'Login successful'}, 200
        
        return {'message': 'Invalid credentials!'}, 401

# ==================== EMPLOYEE ENDPOINTS ====================

class EmployeeList(Resource):
    @token_required
    def get(self, current_user):
        """Get all employees with filtering and pagination"""
        page = request.args.get('page', 1, type=int)
        department = request.args.get('department', None)
        role = request.args.get('role', None)
        
        # Filter employees
        filtered_employees = employees_db
        
        if department:
            filtered_employees = [e for e in filtered_employees if e.get('department') == department]
        
        if role:
            filtered_employees = [e for e in filtered_employees if e.get('role') == role]
        
        # Pagination (10 per page)
        items_per_page = 10
        total_pages = max(1, (len(filtered_employees) + items_per_page - 1) // items_per_page)
        
        if page < 1 or page > total_pages:
            return {'message': 'Invalid page number'}, 400
        
        start_idx = (page - 1) * items_per_page
        end_idx = start_idx + items_per_page
        
        paginated_employees = filtered_employees[start_idx:end_idx]
        
        return {
            'page': page,
            'total_pages': total_pages,
            'total_employees': len(filtered_employees),
            'employees': paginated_employees
        }, 200
    
    @token_required
    def post(self, current_user):
        """Create a new employee"""
        data = request.get_json()
        
        # Validation
        if not data:
            return {'message': 'No data provided'}, 400
        
        if not data.get('name') or data.get('name').strip() == '':
            return {'message': 'Name is required and cannot be empty'}, 400
        
        if not data.get('email'):
            return {'message': 'Email is required'}, 400
        
        if not validate_email(data['email']):
            return {'message': 'Invalid email format'}, 400
        
        if email_exists(data['email']):
            return {'message': 'Email already exists'}, 400
        
        # Create new employee
        new_employee = {
            'id': len(employees_db) + 1,
            'name': data['name'].strip(),
            'email': data['email'].strip(),
            'department': data.get('department', None),
            'role': data.get('role', None),
            'date_joined': datetime.now().strftime('%Y-%m-%d')
        }
        
        employees_db.append(new_employee)
        
        return new_employee, 201

class EmployeeDetail(Resource):
    @token_required
    def get(self, current_user, id):
        """Get a single employee by ID"""
        for emp in employees_db:
            if emp['id'] == id:
                return emp, 200
        
        return {'message': f'Employee with ID {id} not found'}, 404
    
    @token_required
    def put(self, current_user, id):
        """Update an employee"""
        data = request.get_json()
        
        # Find employee
        employee = None
        for emp in employees_db:
            if emp['id'] == id:
                employee = emp
                break
        
        if not employee:
            return {'message': f'Employee with ID {id} not found'}, 404
        
        # Validate and update
        if 'name' in data:
            if not data['name'] or data['name'].strip() == '':
                return {'message': 'Name cannot be empty'}, 400
            employee['name'] = data['name'].strip()
        
        if 'email' in data:
            if not validate_email(data['email']):
                return {'message': 'Invalid email format'}, 400
            if email_exists(data['email'], exclude_id=id):
                return {'message': 'Email already exists'}, 400
            employee['email'] = data['email'].strip()
        
        if 'department' in data:
            employee['department'] = data['department']
        
        if 'role' in data:
            employee['role'] = data['role']
        
        return employee, 200
    
    @token_required
    def delete(self, current_user, id):
        """Delete an employee"""
        for i, emp in enumerate(employees_db):
            if emp['id'] == id:
                employees_db.pop(i)
                return '', 204
        
        return {'message': f'Employee with ID {id} not found'}, 404

# ==================== REGISTER ROUTES ====================

api.add_resource(Login, '/api/auth/login')
api.add_resource(EmployeeList, '/api/employees')
api.add_resource(EmployeeDetail, '/api/employees/<int:id>')

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return {'message': 'Endpoint not found'}, 404

@app.errorhandler(500)
def server_error(error):
    return {'message': 'Internal server error'}, 500

# ==================== MAIN ====================

if __name__ == '__main__':
    print(" Starting Employee Management API...")
    print(" Available Endpoints:")
    print("   - POST   /api/auth/login              (Get authentication token)")
    print("   - POST   /api/employees               (Create employee)")
    print("   - GET    /api/employees               (List all employees)")
    print("   - GET    /api/employees/<id>          (Get single employee)")
    print("   - PUT    /api/employees/<id>          (Update employee)")
    print("   - DELETE /api/employees/<id>          (Delete employee)")
    print("\n Server running on http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
