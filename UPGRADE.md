# Hotel PMS – application upgrade

This is a local, functional staff-facing portfolio prototype built around the original MySQL schema. It does not replace the original SQL script, the ER diagram, the README, or your private .env.

## Set up inside your existing repository

1. Stop Flask (Ctrl+C). From the project directory, confirm the branch with git status.
2. Back up or commit your current app files before replacing them. Never commit .env or .venv.
3. Extract this ZIP into your existing hotel-reservation-system folder, accepting replacement of the app files.
4. Activate the existing virtual environment: source .venv/bin/activate
5. As root, open permissions.sql in MySQL Workbench and run its GRANT statements. These give your existing hotel_app user permission to perform limited writes. No seed data or tables are modified.
6. Run python database.py. Your current room count should appear.
7. Run python -m unittest -v test_app.py (offline smoke tests).
8. Run python -m flask --app app run --port 8000
9. Open http://127.0.0.1:8000 in your browser.

## Try a real workflow

- Guests: register a fictional guest with an example.com email.
- Reservations: search dates, choose an available room and staff member, create the reservation.
- Calendar: check that the booking appears over the correct nights. Try overlapping dates for the same room; the application should reject the conflicting stay (including if availability changed after searching).
- Reservation details: reschedule a confirmed booking, record a fictional payment, and add services.
- On the check-in date, confirm that check-in updates RoomStatus to Occupied; check-out releases the room.
- Reports: see receipts grouped by payment month and service charges grouped by type.

## Technical showcase

- Room and room type: JOIN.
- Reservations: JOIN Guest, Room, RoomType and Staff.
- Availability: NOT EXISTS and half-open date range (check-in inclusive; check-out exclusive).
- Concurrent booking creation and date changes: lock the Room row, then perform the overlap check and write in one transaction (for writes using this app, assuming InnoDB).
- Reports: GROUP BY, aggregate sums/counts, and LEFT JOIN.
- The application uses parameterized SQL and private environment variables. Forms use a session CSRF token.

## Important boundaries

- Tested using Python/Flask and mocked MySQL cursors. The user's actual MySQL server was not accessible from the build environment; run the local workflow above to verify actual database operations and privileges.
- The application is a local demo, not production-ready. It has no user authentication or role-based authorization. Do not expose it directly to the internet. Before a public deployment, implement authentication, role checks, production server configuration, HTTPS, and a separate disposable demo database.
- Original sample data includes contact information; use wholly fictional guest/staff records with example.com addresses before sharing or publishing. Do not commit real personal data or credentials. Existing sample data may have stale room statuses or past checked-in reservations; this app does not silently fix those records.
- Payment records are bookkeeping only; no payment gateway and no card data collection. Estimates use current room/service catalog rates because the original schema does not store per-booking price snapshots.
- Room types, catalog prices, staff records and guest history are view-only except registering new guests. No delete operations are provided. Cancellation changes reservation status instead of deleting the record.
- Dates use the machine's local calendar date. Direct SQL writes outside the application can bypass the application checks; use the application's booking workflows.
