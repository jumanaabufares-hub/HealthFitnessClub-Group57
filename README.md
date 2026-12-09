# Health and Fitness Club Management System

## Project Overview

A database driven Health and Fitness Club Management System built using **Python, SQLAlchemy ORM, and PostgreSQL**.

The system supports three roles: **Members, Trainers, and Administrative Staff**.

### 1. Member Management
Members can register and update their personal information, create and manage fitness goals, and track their progress through health metrics. The system also supports billing and payment management, allowing invoices to be generated, purchased services to be recorded as line items, and payment statuses to be tracked.

### 2. Trainer Management
The system manages trainer profiles, availability, and schedules. Trainers can have personal training sessions and group fitness classes assigned to them. Scheduling validations prevent overlapping bookings and ensure sessions occur within trainer availability.

### 3. Administrative Staff Management
Administrative staff can manage training rooms, personal training sessions, and group fitness classes, including creating, updating, cancelling, and rescheduling bookings. The system supports member class registrations, room capacity limits, and scheduling conflict prevention. Billing operations also support invoice generation, service charges, payment recording, and invoice status tracking.

## Setup

**1. Install dependencies:**
```bash
SQLAlchemy
psycopg[binary]
python-dotenv
```

**2. Create a `.env` file** in the project root:
```dotenv
DB_USER=your_username
DB_PWD=your_password
DB_HOST=127.0.0.1
DB_PORT=5433
DB_NAME=health_fitness_club
```

The `.env` file is excluded from GitHub using `.gitignore`.

**3. Connect to the university VPN.**

**4. In terminal run:**
```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:5433:127.0.0.1:5432 YOUR_USERNAME@SERVER_IP
```

Replace the username and server IP with your connection details. Keep the SSH terminal open.

**Load sample data (run once, before the CLI):**
```bash
python -m app.seed
```

## Building and Running

**1. Verify the PostgreSQL connection:**
```bash
python -c "from database import engine; conn = engine.connect(); print('DB Connected'); conn.close()"
```

**2. Run member operations:**
```bash
python -m app.member_operations
```

**3. Run billing operations:**
```bash
python -m app.billing_operations
```

**4. Run trainer operations:**

```bash
python -m app.trainer_operations
```

**5. Run personal training session operations:**

```bash
python -m app.pt_session_operations
```

**6. Run room and group class operations:**

```bash
python -m app.room_class_operations
```

**7. Run member dashboard operations:**

```bash
python -m app.dashboard_operations
```

### Running the Application (CLI)

After setting up the database connection and installing the dependencies, run:

```bash
python main.py
```
The CLI provides three role-based menus:

- **Member:** Manage profiles, fitness goals, health metrics, and dashboard.
- **Trainer:** Manage availability and view schedules.
- **Administrative Staff:** Manage personal training sessions, group classes, invoices, and payments.

**Select a role, choose an operation, and follow the prompts. Enter 0 to go back or exit.**