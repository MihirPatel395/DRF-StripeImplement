# B2B SaaS Subscription Management Platform

## Overview
This project is a **SaaS platform** for companies to subscribe to plans, invite team members, and access specific modules based on their subscription plan.  

It is designed to handle **multi-tenant management**, **role-based access control**, **subscription-based module access**, and **secure online payments via Stripe**.

---

## Core Concepts

### 1. Entities & Relationships

- **Company**
  - Fields: `name`, `address`, `created_by` (FK to User as company owner)
- **User**
  - Extends Django `AbstractUser`
  - Fields: `role` (Owner, Admin, Member), `company` (FK), `is_active`
- **SubscriptionPlan**
  - Fields: `plan_name` (Free, Basic, Pro), `max_users_allowed`, `price_per_month`
  - Many-to-Many relation with `Module`
- **Module**
  - Fields: `name` (CRM, Analytics, Billing, etc.), `description`
- **CompanySubscription**
  - Fields: `company` (FK), `plan` (FK), `start_date`, `end_date`, `is_active`

---

## Authentication & Authorization

- Uses **JWT** via `djangorestframework-simplejwt`
- Every protected API requires:
  ```http
  Authorization: Bearer <access_token>