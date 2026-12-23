-- Runs ONLY when a fresh Docker MySQL volume is initialized.
-- The original coursework SQL is imported first; its file remains unchanged.
-- This user is for the isolated local demo only, not an internet deployment.
CREATE USER IF NOT EXISTS 'hotel_demo'@'%' IDENTIFIED BY 'hotel-local-demo-only';
GRANT SELECT ON hotel_reservation_system.* TO 'hotel_demo'@'%';
GRANT INSERT ON hotel_reservation_system.Guest TO 'hotel_demo'@'%';
GRANT INSERT, UPDATE ON hotel_reservation_system.Reservation TO 'hotel_demo'@'%';
GRANT UPDATE ON hotel_reservation_system.Room TO 'hotel_demo'@'%';
GRANT INSERT, UPDATE ON hotel_reservation_system.Payment TO 'hotel_demo'@'%';
GRANT INSERT, UPDATE ON hotel_reservation_system.ReservationService TO 'hotel_demo'@'%';

USE hotel_reservation_system;

-- Move the original sample time window so December 1, 2026 corresponds to
-- initialization day. This keeps arrivals and checked-in guests demonstrable.
-- Applies only to the new container's sample records, never to your Mac's DB.
SET @demo_offset = DATEDIFF(CURDATE(), '2026-12-01');

UPDATE Reservation
SET CheckInDate = DATE_ADD(CheckInDate, INTERVAL @demo_offset DAY),
    CheckOutDate = DATE_ADD(CheckOutDate, INTERVAL @demo_offset DAY),
    BookingDate = DATE_ADD(BookingDate, INTERVAL @demo_offset DAY);

UPDATE Payment
SET PaymentDate = DATE_ADD(PaymentDate, INTERVAL @demo_offset DAY);
