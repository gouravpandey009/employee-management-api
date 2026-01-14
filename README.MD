# Employee Management API

A simple REST API for managing employees in a company with CRUD operations, authentication, and filtering capabilities.

## Features

- **CRUD Operations**: Create, Read, Update, Delete employees
- **Authentication**: JWT-based token authentication
- **Filtering**: Filter employees by department or role
- **Pagination**: Paginated employee lists (10 per page)
- **Validation**: Email validation and uniqueness checks
- **Error Handling**: Proper HTTP status codes and error messages
- **Testing**: Comprehensive unit tests

## Live Demo

Postman Public Documentation (Live Demo):
https://documenter.getpostman.com/view/31280959/2sBXVhCqFF

## Requirements

- Python 3.8+
- Windows, Mac, or Linux

## Installation & Setup

### 1. Create Project Folder
```bash
mkdir employee_management_api
cd employee_management_api
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

## Running the API

```bash
python app.py
```

The API will start on `http://127.0.0.1:5000`

## Authentication

Before accessing any endpoint, you must get a token:

### 1. Login
```
POST /api/auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "admin123"
}
```

Response:
```json
{
  "token": "eyJ0eXAiOiJKV1QiLC...",
  "message": "Login successful"
}
```

### 2. Use Token in Requests

Add the token to the `Authorization` header:
```
Authorization: Bearer YOUR_TOKEN_HERE
```

## API Endpoints

### 1. List All Employees
```
GET /api/employees
```

**With Pagination:**
```
GET /api/employees?page=1
```

**With Filtering:**
```
GET /api/employees?department=Engineering
GET /api/employees?role=Developer
GET /api/employees?department=HR&page=1
```

**Response (200 OK):**
```json
{
  "page": 1,
  "total_pages": 2,
  "total_employees": 15,
  "employees": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "department": "Engineering",
      "role": "Developer",
      "date_joined": "2024-01-14"
    }
  ]
}
```

### 2. Get Single Employee
```
GET /api/employees/{id}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "department": "Engineering",
  "role": "Developer",
  "date_joined": "2024-01-14"
}
```

**Response (404 Not Found):**
```json
{
  "message": "Employee with ID 999 not found"
}
```

### 3. Create Employee
```
POST /api/employees
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "department": "Engineering",
  "role": "Developer"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "department": "Engineering",
  "role": "Developer",
  "date_joined": "2024-01-14"
}
```

**Response (400 Bad Request - Duplicate Email):**
```json
{
  "message": "Email already exists"
}
```

### 4. Update Employee
```
PUT /api/employees/{id}
Content-Type: application/json

{
  "department": "Sales",
  "role": "Manager"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "department": "Sales",
  "role": "Manager",
  "date_joined": "2024-01-14"
}
```

### 5. Delete Employee
```
DELETE /api/employees/{id}
```

**Response (204 No Content):**
(No body, just status 204)

**Response (404 Not Found):**
```json
{
  "message": "Employee with ID 999 not found"
}
```

## HTTP Status Codes

- **200 OK**: Successful GET or PUT request
- **201 Created**: Successful POST request
- **204 No Content**: Successful DELETE request
- **400 Bad Request**: Validation error
- **401 Unauthorized**: Missing or invalid token
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

## Testing

Run the test suite:
```bash
pytest test_api.py -v
```

Or with unittest:
```bash
python -m unittest test_api.py -v
```

Tests include:
- Authentication tests
- CRUD operation tests
- Validation tests
- Filtering tests
- Pagination tests
- Error handling tests

## Testing with Postman

1. Import the provided Postman collection (optional)
2. Login to get a token
3. Add token to `Authorization` header in Postman
4. Test each endpoint

## Project Structure

```
employee_management_api/
├── app.py              # Main Flask application
├── test_api.py         # Unit tests
├── requirements.txt    # Dependencies
└── README.md          # This file
```

## Error Handling

The API returns appropriate error messages:

| Error | Status | Message |
|-------|--------|---------|
| Missing token | 401 | Token is missing! |
| Invalid token | 401 | Token is invalid! |
| Expired token | 401 | Token has expired! |
| Invalid email | 400 | Invalid email format |
| Duplicate email | 400 | Email already exists |
| Empty name | 400 | Name is required and cannot be empty |
| Not found | 404 | Employee with ID {id} not found |

## Security Notes

- In production, use proper password hashing (bcrypt)
- Use environment variables for SECRET_KEY
- Use HTTPS for all requests
- Store tokens securely
- Implement rate limiting
- Use a proper database instead of in-memory storage

## Notes

- The API uses in-memory storage (data is lost when the server restarts)
- Default credentials: `username: admin`, `password: admin123`
- Tokens expire after 24 hours

---


