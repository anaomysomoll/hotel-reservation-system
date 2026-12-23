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

## Technologies

- Python
- Flask
- MySQL
- SQL
- HTML and CSS
- Jinja2
- Git and GitHub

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

## Installation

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
