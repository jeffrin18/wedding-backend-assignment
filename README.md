# Organization Management Service (Backend Intern Assignment)

A multi-tenant backend service built with **FastAPI** and **MongoDB** that allows for the creation, management, and secure deletion of organizations. Each organization is isolated with its own database collection, adhering to a hybrid multi-tenant architecture.

## 🛠 Tech Stack
* **Language:** Python 3.10+
* **Framework:** FastAPI
* **Database:** MongoDB (using PyMongo)
* **Authentication:** JWT (JSON Web Tokens) with Bcrypt password hashing
* **Documentation:** Swagger UI (built-in)

## 🚀 Features Implemented
1.  **Multi-Tenancy:** * **Master Database:** Stores global metadata (admin users, organization list).
    * **Dynamic Collections:** Automatically creates a separate collection (e.g., `org_Tesla`) for every new organization to ensure data isolation.
2.  **Authentication & Security:**
    * Secure Admin Login returning JWT Bearer tokens.
    * Password hashing using Bcrypt.
    * Role-based access control (Admins can only delete their own organization).
3.  **REST APIs:**
    * `POST /org/create`: Registers a new org and provisions the database.
    * `POST /admin/login`: Authenticates users.
    * `DELETE /org/delete`: Removes the organization, its admin, and **drops** its specific database collection.

## ⚙️ Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <YOUR_GITHUB_REPO_LINK_HERE>
    cd wedding-company-backend
    ```

2.  **Create and Activate Virtual Environment:**
    ```bash
    python -m venv venv
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Server:**
    ```bash
    uvicorn main:app --reload
    ```

5.  **Access API Docs:**
    Open your browser to: `http://127.0.0.1:8000/docs`

## 📐 Architecture & Design Choices

## High-Level Architecture
![Project Diagram](architecture_diagram.png)

**Why Multi-Tenancy with Separate Collections?**
I chose to use a separate MongoDB collection for each organization (Database-per-Tenant approach within a shared cluster). 
* **Pros:** strict data isolation (an error in one org's query cannot leak data to another), easier backup/restore for specific clients, and scalability (collections can be sharded).
* **Trade-offs:** slightly higher complexity in connection management compared to a single table with an `org_id` column.

**Scalability:**
This architecture is highly scalable. As the number of organizations grows, MongoDB handles large numbers of collections efficiently. If a specific organization grows too large, its collection can be moved to a dedicated shard without affecting others.

## ⏱️ Time Spent
Approximately 3-4 hours, including design, implementation, and testing.

