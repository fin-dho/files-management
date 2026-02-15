### Author: Dung Ho
### Email: fin.dungho@gmail.com
### Phone number: +358 449865555


## Overview
A Django REST API for file management, supporting user authentication, organization-based access, and fine-grained file permissions. The service is containerized with Docker and supports both local and production deployments. Features include:
- User and organization management
- File upload, download, and view permissions
- Token and session authentication
- PostgreSQL (Docker) or SQLite (local) database
- MinIO S3-compatible storage (Docker) or local filesystem
- API documentation with OpenAPI/Swagger

## Requirements
- Python 3.10+ (3.12 recommended)
- Docker & Docker Compose
- PostgreSQL 16 (Docker) or SQLite (local)

## How to Set Up

### With Docker (Recommended)
1. Copy `.env.example` to `.env` and set secrets/keys as needed.
    ```bash
    cp .env.example .env
    ``` 
2. Start all services: (DB migrate and seed data also run, see more in _entrypoint.sh_ script)
    ```bash
    docker-compose up -d
    ```
3. Stop and remove all services
    ```bash
    docker-compose --rmi all
    ```
4. Access the API at http://localhost:8000/api/ and admin at http://localhost:8000/admin/
Default Admin user from seed data
    ```
    admin/admin123
    ```

### Local Setup (Without Docker)

#### Prerequisites

- **Python 3.10 or higher required** (Django 5.1.3 requirement)

#### Setup Steps

1. Create Virtual Environment
   ```bash
   python3.12 -m venv venv
   source venv/bin/activate
   ```
2. Install Dependencies
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Create Local Environment File
   ```bash
   cp .env.local .env
4. Run Migrations
   ```bash
   python manage.py migrate
   ```
5. Create Superuser
   ```bash
   python manage.py createsuperuser
   ```
   Or use seed data:
   ```bash
   python manage.py seed_data
   ```
6. Collect Static Files
   ```bash
   python manage.py collectstatic --noinput
   ```
7. Run Development Server
   ```bash
   python manage.py runserver
   ```
8. Access:
   - API: http://127.0.0.1:8000/api/
   - Admin: http://127.0.0.1:8000/admin/
   - API Docs: http://127.0.0.1:8000/api/docs/


## How to Test

### Automated Tests

#### With Docker
Run all backend tests:
```bash
docker-compose exec backend pytest
```
Run a specific test:
```bash
docker-compose exec backend pytest tests/api/test_files.py::TestFileAPI::test_upload_file
```

#### Local (venv)
Run all tests:
```bash
pytest
```

---

### How to Test the API

You can test the API manually using tools like curl or Postman. The API is available at:

`http://127.0.0.1:8000/api/`

For User permissions, manage via Django DRF Admin panel. You can also test other features like Files (upload, download, view), Organizations (create, delete); Download records.
Available at:

`http://127.0.0.1:8000/admin/`


#### 1. Obtain an Auth Token for user with valid permisions for file operations

```bash
curl -X POST \
   -H "Content-Type: application/json" \
   -d '{"username": "<your-username>", "password": "<your-password>"}' \
   http://localhost:8000/api/auth/token/
```
Response will include a token:
```json
{"token": "<authorized-token>"}
```

#### 2. Use the Token for Authenticated Requests

Example: List files
```bash
curl --location 'http://localhost:8000/api/files' \
-H 'Authorization: Token <authorized-token>'
```
Example response
```json
{
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "name": "test upload by admin",
            "original_filename": "meow11.jpg",
            "file": "http://minio:9000/filemanagement/uploads/2025/12/12/005632_9540e443.jpg",
            "file_url": "http://localhost:8000/api/files/1/download/",
            "file_size": 544809,
            "content_type": "image/jpeg",
            "organization": 1,
            "organization_name": "PwC",
            "uploaded_by": 6,
            "uploaded_by_username": "admin",
            "download_count": 11,
            "created_at": "2025-12-12T00:56:32.700515Z",
            "updated_at": "2025-12-12T00:56:32.700523Z"
        }
    ]
}
```

#### 3. Upload a File

```bash
curl -X POST 'http://localhost:8000/api/files/' \
-H 'Authorization: Token <authorized-token>' \
-F 'file=@"/path/to/testfile.pdf"' \
-F 'name="test upload by <user>"'
```

#### 4. Download a File: saved to current path where you run the command

```bash
curl -OJ http://localhost:8000/api/files/<file_id>/download/ \
-H 'Authorization: Token <authorized-token>'
```

#### 5. View download record

- For a specific file
    ```bash
    curl --location 'http://localhost:8000/api/files/1/downloads' \
    -H 'Authorization: Token <authorized-token>'
    ```
    OR
    ```bash
    curl --location 'http://localhost:8000/api/downloads/?file=1' \
    -H 'Authorization: Token <authorized-token>'
    ```
    Example
    ```json
    {
      "count": 3,
      "next": null,
      "previous": null,
      "results": [
          {
              "id": 1,
              "user": 6,
              "user_username": "admin",
              "file": 1,
              "file_name": "test upload by admin",
              "downloaded_at": "2025-12-12T01:11:14.526910Z",
              "ip_address": "192.168.65.1"
          },
          {
              "id": 2,
              "user": 6,
              "user_username": "admin",
              "file": 1,
              "file_name": "test upload by admin",
              "downloaded_at": "2025-12-12T01:11:01.812719Z",
              "ip_address": "192.168.65.1"
          },
          {
              "id": 3,
              "user": 6,
              "user_username": "admin",
              "file": 1,
              "file_name": "test upload by admin",
              "downloaded_at": "2025-12-12T01:02:02.309777Z",
              "ip_address": "192.168.65.1"
          }
      ]
  }
    ```

- For a specific user
  ```bash
  curl --location 'http://localhost:8000/api/downloads/?user=6' \
  -H 'Authorization: Token <authorized-token>'
  ```

- For both user and file params
  ```bash
  curl --location 'http://localhost:8000/api/downloads/?user=6&file=1' \
  -H 'Authorization: Token <authorized-token>'
  ```


#### 6. View Organizations
```bash
curl --location 'http://localhost:8000/api/organizations/' \
  -H 'Authorization: Token <authorized-token>'
```

Example
```json
{
    "count": 3,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 2,
            "name": "IconicChain",
            "description": "Software solution company",
            "total_downloads": 0,
            "file_count": 0,
            "user_count": 2,
            "created_at": "2025-12-12T00:12:47.078674Z"
        },
        {
            "id": 3,
            "name": "Nokia",
            "description": "Network & Telecommunications company",
            "total_downloads": 0,
            "file_count": 0,
            "user_count": 1,
            "created_at": "2025-12-12T00:12:47.079156Z"
        },
        {
            "id": 1,
            "name": "PwC",
            "description": "Financial & Audit services firm",
            "total_downloads": 11,
            "file_count": 1,
            "user_count": 3,
            "created_at": "2025-12-12T00:12:47.077885Z"
        }
    ]
}
```

#### 7. Invalid user or user does not have permission

```bash
{
    "detail": "You do not have permission to perform this action."
}
```

#### 8. API Documentation

Interactive API docs are available at:
- API Docs: `http://localhost:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`


### Users management
New user can be created by run command `create_user`. See more options from `create_user.py`.

```bash
python manage.py create_user username email organization [options]

# If run with Docker
docker-compose exec backend python manage.py create_user username email organization [options]
```

| Argument      | Required | Description                  |
|---------------|----------|------------------------------|
| `username`    | Yes      | Username for the new user    |
| `email`       | Yes      | Email address                |
| `organization`| Yes      | Organization name or ID      |


#### Examples

Create user with all permissions:
```bash
python manage.py create_user admin admin@filestores.com "File Store Corp" --password admin123 --all-permissions
```

Update user, remove upload permission, add view:
```bash
python manage.py create_user admin admin@filestores.com "File Store Corp" --update --remove-upload
```
