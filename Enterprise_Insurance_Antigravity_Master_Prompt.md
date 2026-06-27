# Enterprise Insurance Management System -- Antigravity Master Prompt

## Objective

Transform my existing **Insurance Agent Portal** into a
**production-ready Enterprise Insurance Management System**.

**IMPORTANT**

-   Do **NOT** create a new project.
-   Use my existing project as the foundation.
-   Preserve all current functionality.
-   Refactor and improve the project to enterprise standards.
-   The final application should be scalable, secure, modular, modern,
    and deployment-ready.

------------------------------------------------------------------------

# Mandatory Development Workflow

Before writing or modifying code, always follow this workflow:

1.  Analyze the complete existing project (backend, frontend, database,
    routes, APIs, templates, configuration, dependencies).
2.  Perform a complete dry run of the existing application.
3.  Identify and fix every:
    -   Runtime error
    -   Build error
    -   Import error
    -   Dependency issue
    -   Security vulnerability
    -   UI issue
    -   API mismatch
    -   Database inconsistency
    -   Console warning
    -   Broken route
    -   Performance bottleneck
4.  Repeat the dry run until **zero known errors** remain.
5.  Only then begin implementing new features.
6.  After every major feature, perform another complete dry run and fix
    all newly introduced issues.
7.  Never leave TODOs, placeholders, mock implementations, commented-out
    code, or partially working features.
8.  Deliver only a fully working, production-ready application.

------------------------------------------------------------------------

# Technology Stack

## Frontend

-   React 19
-   Vite
-   TypeScript
-   Tailwind CSS
-   Shadcn UI
-   React Router
-   React Query
-   Axios
-   Framer Motion
-   Chart.js
-   Lucide Icons

## Backend

-   Flask
-   Flask Blueprints
-   Flask RESTful API
-   JWT Authentication
-   Flask-Mail
-   Flask-CORS
-   Flask-WTF
-   Flask-Limiter
-   Marshmallow
-   Pydantic
-   bcrypt
-   python-dotenv
-   Structured logging

## Database

-   MongoDB Atlas
-   PyMongo
-   Aggregation Pipelines
-   Indexes
-   Validation

------------------------------------------------------------------------

# Project Structure

``` text
backend/
    config/
    models/
    routes/
    controllers/
    services/
    middleware/
    validators/
    utils/

frontend/
    src/
        components/
        pages/
        layouts/
        hooks/
        services/
        contexts/
        assets/
```

------------------------------------------------------------------------

# Security Requirements

Implement enterprise-grade security.

-   Store all secrets in `.env`
-   Never hardcode Mongo URI
-   Never hardcode SMTP credentials
-   Never hardcode JWT secrets
-   bcrypt password hashing
-   JWT Authentication
-   Refresh Tokens
-   Role Based Access Control
-   CSRF Protection
-   Secure Cookies
-   CORS Configuration
-   Input Validation
-   Input Sanitization
-   XSS Protection
-   NoSQL Injection Prevention
-   Rate Limiting
-   Helmet-style security headers
-   Password policy
-   Email verification
-   OTP verification
-   Forgot Password
-   Reset Password
-   Audit logging

------------------------------------------------------------------------

# Roles

-   Admin
-   Manager
-   Agent
-   Customer

Each role must have separate dashboards and permissions.

------------------------------------------------------------------------

# UI / UX

Replace Bootstrap with:

-   Tailwind CSS
-   Shadcn UI

Implement:

-   Modern SaaS dashboard
-   Glassmorphism
-   Dark / Light mode
-   Responsive design
-   Animated sidebar
-   Skeleton loading
-   Toast notifications
-   Beautiful forms
-   Professional tables
-   Search everywhere
-   Command palette
-   Premium login page
-   Landing page
-   Framer Motion animations

------------------------------------------------------------------------

# Dashboard

Include:

-   Total Policies
-   Today's Policies
-   Monthly Revenue
-   Premium Collection
-   Pending Renewals
-   Claims
-   Pending Claims
-   Agent Performance
-   Company Performance
-   Charts
-   Recent Activity

------------------------------------------------------------------------

# Policy Management

Preserve all current functionality and improve with:

-   Pagination
-   Search
-   Filters
-   Sorting
-   PDF Export
-   Excel Export
-   Timeline
-   History
-   Status Tracking
-   Bulk Import
-   Bulk Export

------------------------------------------------------------------------

# Customer Module

Store:

-   Personal Details
-   Address
-   Nominee
-   Documents
-   Medical History
-   Claims
-   Policy History
-   Communication History

------------------------------------------------------------------------

# Claims

Workflow:

Submitted → Review → Investigation → Approved/Rejected → Paid

Support attachments, notes, and timeline.

------------------------------------------------------------------------

# Notifications

Support:

-   Email
-   SMS
-   WhatsApp
-   In-App Notifications
-   Renewal reminders
-   Claim updates

------------------------------------------------------------------------

# Reports

Generate:

-   Revenue Reports
-   Monthly Reports
-   Company Reports
-   Agent Reports
-   Customer Reports
-   Claims Reports
-   Renewal Reports
-   PDF
-   Excel

------------------------------------------------------------------------

# REST API

Convert backend to REST APIs.

Support:

-   GET
-   POST
-   PUT
-   PATCH
-   DELETE

Version APIs:

`/api/v1`

Generate Swagger/OpenAPI documentation.

------------------------------------------------------------------------

# Database

Improve MongoDB:

-   Indexes
-   Aggregation
-   Validation
-   Soft Delete
-   Audit Collections

------------------------------------------------------------------------

# Logging

Use Python logging.

Generate:

-   logs/application.log
-   logs/error.log
-   logs/access.log

------------------------------------------------------------------------

# Testing

Implement:

-   Unit Tests
-   Integration Tests
-   API Tests
-   End-to-End Tests where applicable

------------------------------------------------------------------------

# DevOps

Create:

-   Dockerfile
-   docker-compose.yml
-   GitHub Actions CI/CD
-   Production configuration
-   Development configuration
-   Nginx configuration

------------------------------------------------------------------------

# Performance

Implement:

-   Pagination
-   Lazy Loading
-   Redis Caching
-   Background Jobs
-   Image Optimization

------------------------------------------------------------------------

# Code Quality

Follow:

-   SOLID Principles
-   Clean Architecture
-   Type Hints
-   PEP 8
-   ESLint
-   Prettier
-   Reusable Components
-   No duplicate code

------------------------------------------------------------------------

# Documentation

Generate:

-   README.md
-   Installation Guide
-   Deployment Guide
-   Developer Guide
-   API Documentation
-   Swagger
-   Architecture Diagram
-   ER Diagram
-   Flow Diagram

------------------------------------------------------------------------

# Existing Features

Do NOT remove:

-   Dashboard
-   Policy Creation
-   Policy Renewal
-   Claims
-   Reports
-   CRUD
-   Search
-   Email
-   MongoDB Integration

Maintain backward compatibility with existing data.

------------------------------------------------------------------------

# Final Quality Checklist

Before considering the project complete:

-   All dependencies installed
-   No build errors
-   No runtime errors
-   No import errors
-   No console warnings
-   No broken routes
-   No broken APIs
-   No security issues
-   No hardcoded secrets
-   Fully responsive
-   Fully tested
-   Fully documented
-   Production-ready
-   Deployable to AWS, Azure, DigitalOcean, or Render

The final application should resemble a commercial enterprise insurance
CRM used by organizations such as PolicyBazaar, HDFC ERGO, ICICI
Lombard, Tata AIG, or Star Health in terms of architecture, quality, UI,
security, scalability, and maintainability.
