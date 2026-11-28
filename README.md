# Health and Fitness Club Management System

## Project Overview

A database Health and Fitness Club Management System built using **Python, SQLAlchemy ORM, and PostgreSQL**.

The system supports three roles: **Members, Trainers, and Administrative Staff**.

### 1. Member Management
Members can register and update their personal information, create and manage fitness goals, and track their progress through health metrics. The system also supports billing and payment management, allowing invoices to be generated, purchased services to be recorded as line items, and payment statuses to be tracked.

### 2. Trainer Management

**............**

### 3. Administrative Staff Management

**............**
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

