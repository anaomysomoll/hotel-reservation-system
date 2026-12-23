# Hotel Property Management System

A full-stack hotel management application built with
Python, Flask, and MySQL.

Originally developed as a relational database project for
my Database Management Systems course at Angelo State
University, this project was expanded into a functional
staff-facing web application.

## Features

- Hotel operations dashboard
- Room availability and status management
- Guest registration and directory
- Reservation creation, modification, and cancellation
- Interactive reservation calendar
- Guest check-in and check-out
- Payment recording and tracking
- Additional hotel service management
- Staff directory
- Revenue and business analytics

## Application Preview

### Overview Dashboard
![Dashboard](screenshots/Screenshot%202026-12-22%20at%209.23.21%E2%80%AFPM.jpg)

### Booking Calendar
![Calendar](screenshots/Screenshot%202026-12-22%20at%209.23.45%E2%80%AFPM.jpg)

### Reservation Management
![Reservations](screenshots/Screenshot%202026-12-22%20at%209.23.37%E2%80%AFPM.jpg)

### Additional Application View
![Application View](screenshots/Screenshot%202026-12-22%20at%209.23.31%E2%80%AFPM.jpg)

## Technologies

- Python
- Flask
- MySQL
- SQL
- HTML and CSS
- Jinja2
- Git and GitHub
- Docker
- Docker Compose

## Database Architecture

The application uses eight relational tables:

| Table | Purpose |
| --- | --- |
| RoomType | Room categories, pricing and capacity |
| Room | Room inventory and status |
| Guest | Guest information |
| Staff | Employee records |
| Reservation | Hotel bookings |
| Payment | Payment records |
| Service | Hotel service catalog |
| ReservationService | Reservation-service relationships |

[View Entity-Relationship Diagram](er-diagram.pdf)

## Technical Implementation

- Relational database modeling
- Primary and foreign key constraints
- SQL joins and aggregate functions
- Parameterized SQL queries
- Date-range availability validation
- Transaction-based reservation operations
- Database-backed CRUD operations
- Environment-based credential management
- CSRF protection for forms

## Quick Start with Docker

The easiest way to run the application is with Docker Desktop.

### Requirements

- Docker Desktop
- Git

### Run the application

```bash
git clone https://github.com/anaomysomoll/hotel-reservation-system.git
cd hotel-reservation-system
docker compose up --build -d
```

Open http://localhost:8080 in your browser.

Docker automatically sets up the Flask application, MySQL database,
and fictional sample data. No separate Python or MySQL installation
is required.

### Stop the application

```bash
docker compose down
```

Database records are preserved between restarts.

For additional instructions, see [Docker Setup](DOCKER.md).

## Manual Installation

Clone the repository:

```bash
git clone https://github.com/anaomysomoll/hotel-reservation-system.git
cd hotel-reservation-system
```

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On a fresh MySQL database, execute
`hotel-reservation-system.sql` to initialize the schema
and sample records.

Create a dedicated `hotel_app` database user in MySQL,
then execute `permissions.sql` as an administrator.

Copy the environment variable template:

```bash
cp .env.example .env
```

Update `.env` with your local database credentials.

Test the database connection:

```bash
python database.py
```

Run the automated smoke tests:

```bash
python -m unittest -v test_app.py
```

Start the application:

```bash
python -m flask --app app run --port 8000
```

Open http://127.0.0.1:8000

## Project Status

Functional local portfolio prototype using fictional
hotel and guest data.

The application records payments but does not process
real financial transactions. Authentication and
production deployment are planned future improvements.

## Author

Anaomy Somoll

B.S. in Computer Science | Minor in Management
Information Systems

Angelo State University
