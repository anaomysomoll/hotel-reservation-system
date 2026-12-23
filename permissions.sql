-- Run as root in MySQL Workbench. Existing SELECT grant is kept.
-- This assumes the hotel_app account from our tutorial already exists.
GRANT SELECT ON hotel_reservation_system.* TO 'hotel_app'@'127.0.0.1';
GRANT INSERT ON hotel_reservation_system.Guest TO 'hotel_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON hotel_reservation_system.Reservation TO 'hotel_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON hotel_reservation_system.Payment TO 'hotel_app'@'127.0.0.1';
GRANT INSERT, UPDATE ON hotel_reservation_system.ReservationService TO 'hotel_app'@'127.0.0.1';
GRANT UPDATE (RoomStatus) ON hotel_reservation_system.Room TO 'hotel_app'@'127.0.0.1';
