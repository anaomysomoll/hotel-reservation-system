# Hotel Reservation System

## Project Overview

A relational database system designed to manage hotel operations, including guest information, room availability, reservations, staff, payments, and additional hotel services.

This project was developed as part of my Database Management Systems coursework at Angelo State University.

## Technologies Used

- MySQL
- SQL
- MySQL Workbench
- Draw.io
- Entity-Relationship Modeling

## Project Features

- Guest and staff information management
- Room classification, pricing, and capacity tracking
- Room availability and reservation management
- Payment records and status tracking
- Hotel service management
- Reservation and service cost calculations
- Revenue analysis
- Staff reservation performance analysis
- Room availability search for specific date ranges

## Database Structure

The database consists of eight relational tables:

| Table | Description |
|---|---|
| RoomType | Room categories, pricing, and capacity |
| Room | Room numbers, floors, and status |
| Guest | Guest information |
| Staff | Hotel employee information |
| Reservation | Booking and reservation details |
| Payment | Payment information and status |
| Service | Additional hotel services |
| ReservationService | Association between reservations and services |

## Entity-Relationship Diagram

[View ER Diagram](hotel_reservation_system.drawio.pdf)

The database uses primary keys, foreign keys, and a composite primary key to establish relationships and maintain referential integrity.

## SQL Concepts Demonstrated

- Database and table creation
- Primary, foreign, and composite keys
- Constraints
- Data insertion
- INNER JOIN and LEFT JOIN
- Subqueries
- Aggregate functions
- GROUP BY and HAVING
- Date calculations using DATEDIFF
- NULL handling using COALESCE
- Date-range availability queries using NOT EXISTS

## How to Run

1. Clone or download this repository.
2. Open MySQL Workbench.
3. Connect to a development MySQL server.
4. Open `hotel-reservation-system.sql`.
5. Execute the script on a fresh database.
6. Run the included queries to explore the results.

The script is intended for initial setup, not repeated execution against an existing database.

## Future Improvements

- Develop a full-stack hotel reservation website.
- Implement a customer booking interface.
- Create an administrative dashboard.
- Add authentication and role-based access.
- Implement transaction-safe booking validation.
- Develop revenue and occupancy analytics.

## Author

**Anaomy Somoll**

B.S. in Computer Science  
Minor in Management Information Systems  
Angelo State University

[GitHub Profile](https://github.com/anaomysomoll)
