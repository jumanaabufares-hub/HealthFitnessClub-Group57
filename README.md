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

## Individual Contributions

### Jumana Abufares

**Code Implementation**

- Created and configured `database.py`, including the SQLAlchemy engine, `SessionLocal`, declarative `Base`, and database connection through `.env` variables.
- Created six SQLAlchemy ORM models: `Member`, `FitnessGoal`, `HealthMetric`, `Invoice`, `InvoiceLineItem`, and `Payment`, including attributes, relationships, and constraints.
- Implemented Member operations: user registration, profile updates, adding and updating fitness goals, recording health metrics, and retrieving health history.
- Implemented Billing operations: generating invoices, adding invoice line items, and recording payments.
- Created the CLI (`main.py`) with role-based menus, dynamic function loading, input validation, and result display.
- Integrated and tested the application, debugged implementation issues, and verified database operations.
- Created and wrote the complete `README.md`, including project overview, functionality, database setup, and execution instructions.

**Report and ER Diagram**

- Created the Member and Billing portions of the ER diagram, including entities, attributes, relationships, and cardinalities.
- Redesigned/corrected the Administrative Staff portion of the ER diagram assigned to another team member.
- Contributed to relational schema mapping and Member/Billing, and Admin documentation.
- Created/organized the report structure.

**Video Demonstration**

- Explained the ER diagram and `database.py` configuration.
- Presented the Member and Billing ORM code and functionality demo.
- Demonstrated successful and failure cases through the CLI and verified results in pgAdmin.

### Rami Hassan

**Code Implementation**

- Built the trainer and PT session models: Trainer, TrainerAvailability (weak entity with a composite key) and PTSession
- Trainer operations: Set Availability (add, update, remove), Trainer Schedule View and Member Lookup
- Member operation: PT Session Scheduling (book, reschedule, cancel), with checks for trainer availability and trainer, room and member clashes
- Wrote the overlap trigger on trainer availability and the member name index
- Wrote the seed script that fills all 13 tables with sample data
- Added models/**init**.py so all model relationships load correctly
- Fixed integration issues in main.py: moved PT sessions and group class registration to the member menu, made Member Lookup visible, and added missing call that creates the dashboard view at startup
- Added the missing add-admin function

**Report and ER diagram**

- Added the trainer and PT session part of the ER diagram
- Wrote the design assumptions, my mapping section, normalization for all 13 tables and the ORM implementation section

**Video Demonstration**

- Recorded the Database Definition section and my Functionality demo

## Demo link:
https://youtu.be/733tOhyWo6Y
