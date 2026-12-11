# SkillSphere – Freelance Marketplace Web Application

## About the Project

SkillSphere is an AI-powered freelance marketplace web application designed to connect clients and freelancers through a collaborative digital platform. It provides opportunities for clients to find skilled professionals and for freelancers to showcase their expertise, manage projects, and grow their careers.

The platform aims to simplify freelance collaboration through project management, skill-based matching, service listings, and communication features.

## Features

- User Registration and Login
- Role-Based Access Control
- Client and Freelancer Profiles
- Skills and Portfolio Management
- Project Posting and Management
- Freelancer Search and Filtering
- Service Listings
- Project Requests and Order Management
- Messaging and Notifications
- Reviews and Ratings
- Admin Dashboard
- AI-Based Freelancer Matching (Planned Enhancement)

## User Roles

### 1. Client
- Create and manage projects.
- Search and hire freelancers.
- Request freelance services.
- Review completed projects.

### 2. Freelancer
- Create professional profiles.
- Showcase skills and portfolios.
- Browse available projects.
- Manage project requests and orders.

### 3. Administrator
- Manage users and platform activities.
- Monitor projects and services.
- Handle reports and disputes.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Django | Web Framework |
| HTML | Web Page Structure |
| CSS | Styling |
| JavaScript | Frontend Functionality |
| PostgreSQL | Database |
| Git & GitHub | Version Control |

## Project Structure

```text
SkillSphere/
│
├── apps/
│   ├── accounts/
│   ├── marketplace/
│   └── ...
│
├── config/
├── templates/
├── static/
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

*Note: Update this structure to match the actual project folders.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/SkillSphere-Freelance-Marketplace-WebApp.git
```

### 2. Navigate to the Project

```bash
cd SkillSphere-Freelance-Marketplace-WebApp
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Start the Development Server

```bash
python manage.py runserver
```

Open your browser:

http://127.0.0.1:8000/

## Future Enhancements

- AI-Powered Freelancer Recommendation System
- Skill Analysis and Profile Evaluation
- Project Budget and Timeline Estimation
- Secure Online Payment Integration
- Advanced Analytics and Reporting
- Improved Real-Time Communication

## License

This project is licensed under the MIT License.
