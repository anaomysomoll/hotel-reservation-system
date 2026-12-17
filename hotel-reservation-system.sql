
CREATE DATABASE IF NOT EXISTS hotel_reservation_system;

USE hotel_reservation_system;

SELECT DATABASE();

USE hotel_reservation_system;

CREATE TABLE IF NOT EXISTS RoomType (
    RoomTypeID INT PRIMARY KEY AUTO_INCREMENT,
    TypeName VARCHAR(50) NOT NULL UNIQUE,
    Description VARCHAR(255),
    PricePerNight DECIMAL(10,2) NOT NULL,
    Capacity INT NOT NULL
);
SHOW TABLES;
DESCRIBE RoomType;

CREATE TABLE IF NOT EXISTS Guest (
    GuestID INT PRIMARY KEY AUTO_INCREMENT,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Phone VARCHAR(20),
    Address VARCHAR(255)
);
DESCRIBE Guest;

CREATE TABLE IF NOT EXISTS Room (
    RoomID INT PRIMARY KEY AUTO_INCREMENT,
    RoomTypeID INT NOT NULL,
    RoomNumber VARCHAR(10) NOT NULL UNIQUE,
    Floor INT NOT NULL,
    RoomStatus VARCHAR(20) NOT NULL DEFAULT 'Available',

    FOREIGN KEY (RoomTypeID)
        REFERENCES RoomType(RoomTypeID)
);
DESCRIBE Room;
SHOW CREATE TABLE Room;

CREATE TABLE IF NOT EXISTS Staff (
    StaffID INT PRIMARY KEY AUTO_INCREMENT,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Position VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Phone VARCHAR(20)
);
DESCRIBE Staff;

CREATE TABLE IF NOT EXISTS Reservation (
    ReservationID INT PRIMARY KEY AUTO_INCREMENT,
    GuestID INT NOT NULL,
    RoomID INT NOT NULL,
    StaffID INT NOT NULL,
    CheckInDate DATE NOT NULL,
    CheckOutDate DATE NOT NULL,
    BookingDate DATE NOT NULL,
    ReservationStatus VARCHAR(20) NOT NULL DEFAULT 'Pending',

    FOREIGN KEY (GuestID) REFERENCES Guest(GuestID),
    FOREIGN KEY (RoomID) REFERENCES Room(RoomID),
    FOREIGN KEY (StaffID) REFERENCES Staff(StaffID)
);
DESCRIBE Reservation;

CREATE TABLE IF NOT EXISTS Payment (
    PaymentID INT PRIMARY KEY AUTO_INCREMENT,
    ReservationID INT NOT NULL,
    Amount DECIMAL(10,2) NOT NULL,
    PaymentDate DATE NOT NULL,
    PaymentMethod VARCHAR(30) NOT NULL,
    PaymentStatus VARCHAR(20) NOT NULL DEFAULT 'Pending',

    FOREIGN KEY (ReservationID)
        REFERENCES Reservation(ReservationID)
);
DESCRIBE Payment;

CREATE TABLE IF NOT EXISTS Service (
    ServiceID INT PRIMARY KEY AUTO_INCREMENT,
    ServiceName VARCHAR(100) NOT NULL UNIQUE,
    ServicePrice DECIMAL(10,2) NOT NULL,
    Description VARCHAR(255)
);
DESCRIBE Service;

CREATE TABLE IF NOT EXISTS ReservationService (
    ReservationID INT NOT NULL,
    ServiceID INT NOT NULL,
    Quantity INT NOT NULL DEFAULT 1,

    PRIMARY KEY (ReservationID, ServiceID),

    FOREIGN KEY (ReservationID)
        REFERENCES Reservation(ReservationID),

    FOREIGN KEY (ServiceID)
        REFERENCES Service(ServiceID)
);
DESCRIBE ReservationService;
SHOW CREATE TABLE ReservationService;

INSERT INTO RoomType
(TypeName, Description, PricePerNight, Capacity)
VALUES
('Standard', 'Comfortable standard room', 80.00, 2),
('Deluxe', 'Spacious deluxe room', 120.00, 3),
('Suite', 'Luxury suite with living area', 200.00, 4),
('Family', 'Room suitable for families', 150.00, 5),
('Single', 'Room for one guest', 60.00, 1),
('Double', 'Room with two beds', 100.00, 2),
('Executive', 'Premium executive room', 180.00, 2),
('Presidential', 'Luxury presidential suite', 350.00, 4),
('Twin', 'Room with two single beds', 110.00, 2),
('Ocean View', 'Room with ocean view', 220.00, 3);
SELECT * FROM RoomType;

DELETE FROM Guest
WHERE GuestID > 0;
ALTER TABLE Guest AUTO_INCREMENT = 1;
SELECT * FROM Guest;

SELECT COUNT(*) AS TotalRecords FROM RoomType; 
INSERT INTO Guest (FirstName, LastName, Email, Phone, Address) 
VALUES 
('Borin', 'Chhon', 'brin@gmail.com', '325-555-0101', 'Dallas, TX'), 
('Doğdu', 'Erdoğan', 'edogdu@gmail.com', '325-555-0102', 'Houston, TX'), 
('Kanharatana', 'Huot', 'khuoty\@gmail.com', '325-555-0103', 'Austin, TX'), 
('Kunyany', 'Somoll', 'kunyanys@gmail.com', '325-555-0104', 'San Angelo, TX'), 
('Jessica', 'Wilson', 'jessica@gmail.com', '325-555-0105', 'Miami, FL'), 
('Dan', 'Anderson', 'daniel@gmail.com', '325-555-0106', 'Seattle, WA'), 
('Yun', 'Lee', 'yunlee@gmail.com', '325-555-0107', 'Chicago, IL'), 
('David', 'Thomas', 'david@gmail.com', '325-555-0108', 'Boston, MA'), 
('Olivia', 'Martin', 'olivia@gmail.com', '325-555-0109', 'Denver, CO'), 
('Roya', 'Choupani', 'roya321@gmail.com', '325-555-0110', 'New York, NY');
SELECT * FROM Guest;


INSERT INTO Room
(RoomTypeID, RoomNumber, Floor, RoomStatus)
VALUES
(1, '101', 1, 'Available'),
(2, '102', 1, 'Occupied'),
(3, '201', 2, 'Available'),
(4, '202', 2, 'Available'),
(5, '103', 1, 'Maintenance'),
(6, '203', 2, 'Occupied'),
(7, '301', 3, 'Available'),
(8, '401', 4, 'Available'),
(9, '302', 3, 'Occupied'),
(10, '402', 4, 'Available');
SELECT * FROM Room;
SELECT COUNT(*) AS TotalRecords FROM Room;

INSERT INTO Staff
(FirstName, LastName, Position, Email, Phone)
VALUES
('Emma', 'Wilson', 'Hotel Manager', 'emma@example.com', '325-555-0201'),
('Liam', 'Brown', 'Receptionist', 'liam@example.com', '325-555-0202'),
('Sophia', 'Davis', 'Receptionist', 'sophia@example.com', '325-555-0203'),
('Noah', 'Lee', 'Reservation Agent', 'noah@example.com', '325-555-0204'),
('Isabella', 'Martin', 'Housekeeping Manager', 'isabella@example.com', '325-555-0205'),
('Oliver', 'Taylor', 'Reservation Agent', 'oliver@example.com', '325-555-0206'),
('Mia', 'Anderson', 'Front Desk Supervisor', 'mia@example.com', '325-555-0207'),
('Lucas', 'Thomas', 'Accountant', 'lucas@example.com', '325-555-0208'),
('Amelia', 'Clark', 'Receptionist', 'amelia@example.com', '325-555-0209'),
('Ethan', 'White', 'Assistant Manager', 'ethan@example.com', '325-555-0210');
SELECT * FROM Staff;
SELECT COUNT(*) AS TotalRecords FROM Staff;

INSERT INTO Reservation
(GuestID, RoomID, StaffID, CheckInDate, CheckOutDate, BookingDate, ReservationStatus)
VALUES
(1, 1, 2, '2026-12-01', '2026-12-04', '2026-11-20', 'Confirmed'),
(2, 2, 3, '2026-11-29', '2026-12-03', '2026-11-21', 'Checked In'),
(3, 3, 4, '2026-12-05', '2026-12-08', '2026-11-22', 'Confirmed'),
(4, 4, 6, '2026-12-10', '2026-12-14', '2026-11-23', 'Pending'),
(5, 1, 7, '2026-12-15', '2026-12-17', '2026-11-24', 'Cancelled'),
(6, 6, 9, '2026-11-28', '2026-12-02', '2026-11-25', 'Checked In'),
(7, 7, 2, '2026-12-18', '2026-12-22', '2026-11-26', 'Confirmed'),
(8, 8, 3, '2026-12-20', '2026-12-25', '2026-11-27', 'Confirmed'),
(9, 9, 4, '2026-11-30', '2026-12-03', '2026-11-28', 'Checked In'),
(10, 10, 6, '2026-12-26', '2026-12-30', '2026-11-29', 'Pending');
SELECT * FROM Reservation;
SELECT COUNT(*) AS TotalRecords FROM Reservation;

INSERT INTO Payment
(ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus)
VALUES
(1, 240.00, '2026-11-20', 'Credit Card', 'Paid'),
(2, 480.00, '2026-11-29', 'Debit Card', 'Paid'),
(3, 600.00, '2026-11-22', 'Credit Card', 'Paid'),
(4, 600.00, '2026-11-23', 'Credit Card', 'Pending'),
(5, 160.00, '2026-11-24', 'Credit Card', 'Refunded'),
(6, 400.00, '2026-11-28', 'Cash', 'Paid'),
(7, 720.00, '2026-11-26', 'Credit Card', 'Paid'),
(8, 1750.00, '2026-11-27', 'Debit Card', 'Paid'),
(9, 330.00, '2026-11-30', 'Cash', 'Paid'),
(10, 880.00, '2026-11-29', 'Credit Card', 'Pending');
SELECT * FROM Payment;
SELECT COUNT(*) AS TotalRecords FROM Payment;

INSERT INTO Service
(ServiceName, ServicePrice, Description)
VALUES
('Breakfast', 20.00, 'Daily breakfast buffet'),
('Room Service', 25.00, 'Food delivery to guest room'),
('Laundry', 15.00, 'Clothing washing and drying'),
('Airport Pickup', 40.00, 'Transportation from airport'),
('Spa', 60.00, 'Relaxation and spa treatment'),
('Parking', 10.00, 'Daily vehicle parking'),
('Gym Access', 15.00, 'Access to fitness facilities'),
('Late Checkout', 30.00, 'Extended checkout time'),
('Extra Bed', 25.00, 'Additional bed for guest room'),
('City Tour', 50.00, 'Guided local sightseeing tour');
SELECT * FROM Service;
SELECT COUNT(*) AS TotalRecords FROM Service;

INSERT INTO ReservationService
(ReservationID, ServiceID, Quantity)
VALUES
(1, 1, 3),
(1, 2, 2),
(2, 3, 1),
(2, 6, 4),
(3, 4, 1),
(3, 5, 2),
(6, 1, 4),
(7, 7, 2),
(8, 9, 1),
(9, 8, 1),
(9, 2, 2),
(10, 10, 2);
SELECT * FROM ReservationService;
SELECT COUNT(*) AS TotalRecords 
FROM ReservationService;

SELECT RoomID, RoomNumber, Floor, RoomStatus
FROM Room
WHERE RoomStatus = 'Available';

SELECT Room.RoomNumber,
       RoomType.TypeName,
       RoomType.PricePerNight,
       RoomType.Capacity
FROM Room
JOIN RoomType
ON Room.RoomTypeID = RoomType.RoomTypeID
ORDER BY Room.RoomNumber;

SELECT Reservation.ReservationID,
       Guest.FirstName,
       Guest.LastName,
       Room.RoomNumber,
       Reservation.CheckInDate,
       Reservation.CheckOutDate
FROM Reservation
JOIN Guest ON Reservation.GuestID = Guest.GuestID

JOIN Room ON Reservation.RoomID = Room.RoomID;
SELECT *
FROM Reservation
WHERE ReservationStatus = 'Confirmed';

SELECT RoomNumber, Floor, RoomStatus
FROM Room
WHERE RoomStatus = 'Occupied';

SELECT Room.RoomNumber,
       RoomType.TypeName,
       RoomType.PricePerNight
FROM Room
JOIN RoomType
ON Room.RoomTypeID = RoomType.RoomTypeID
WHERE RoomType.PricePerNight <= 150
ORDER BY RoomType.PricePerNight;

SELECT COUNT(*) AS TotalGuests
FROM Guest;

SELECT ROUND(AVG(PricePerNight), 2)
       AS AverageRoomPrice
FROM RoomType;

SELECT TypeName, PricePerNight
FROM RoomType
WHERE PricePerNight = (
    SELECT MAX(PricePerNight)
    FROM RoomType
);

SELECT TypeName, PricePerNight
FROM RoomType
WHERE PricePerNight = (
    SELECT MIN(PricePerNight)
    FROM RoomType
);

SELECT ReservationStatus,
       COUNT(*) AS TotalReservations
FROM Reservation
GROUP BY ReservationStatus;

SELECT SUM(Amount) AS TotalReceived
FROM Payment
WHERE PaymentStatus = 'Paid';

SELECT ReservationID,
       Amount,
       PaymentDate,
       PaymentMethod,
       PaymentStatus
FROM Payment
WHERE PaymentStatus = 'Pending';

SELECT Staff.StaffID,
       Staff.FirstName,
       Staff.LastName,
       COUNT(Reservation.ReservationID)
       AS TotalReservations
FROM Staff
LEFT JOIN Reservation
ON Staff.StaffID = Reservation.StaffID
GROUP BY Staff.StaffID,
         Staff.FirstName,
         Staff.LastName
ORDER BY TotalReservations DESC;

SELECT Staff.StaffID,
       Staff.FirstName,
       Staff.LastName,
       COUNT(Reservation.ReservationID)
       AS TotalReservations
FROM Staff

JOIN Reservation
ON Staff.StaffID = Reservation.StaffID
GROUP BY Staff.StaffID,
         Staff.FirstName,
         Staff.LastName
HAVING COUNT(Reservation.ReservationID) > 1;

SELECT ReservationID,
       CheckInDate,
       CheckOutDate,
       DATEDIFF(CheckOutDate, CheckInDate)
       AS TotalNights
FROM Reservation;

SELECT Reservation.ReservationID,
       Room.RoomNumber,
       RoomType.PricePerNight,
       DATEDIFF(Reservation.CheckOutDate,
                Reservation.CheckInDate)
       AS TotalNights,
       DATEDIFF(Reservation.CheckOutDate,
                Reservation.CheckInDate)
       * RoomType.PricePerNight AS TotalRoomCost
FROM Reservation
JOIN Room
ON Reservation.RoomID = Room.RoomID
JOIN RoomType
ON Room.RoomTypeID = RoomType.RoomTypeID;

SELECT ReservationService.ReservationID,
       Service.ServiceName,
       ReservationService.Quantity,
       Service.ServicePrice
FROM ReservationService
JOIN Service
ON ReservationService.ServiceID = Service.ServiceID;

SELECT Reservation.ReservationID,
       COALESCE(
           SUM(ReservationService.Quantity
               * Service.ServicePrice), 0
       ) AS TotalServiceCost
FROM Reservation
LEFT JOIN ReservationService
ON Reservation.ReservationID =
   ReservationService.ReservationID
LEFT JOIN Service
ON ReservationService.ServiceID = Service.ServiceID
GROUP BY Reservation.ReservationID;

SELECT Room.RoomNumber,
       RoomType.TypeName,
       RoomType.PricePerNight
FROM Room
JOIN RoomType
ON Room.RoomTypeID = RoomType.RoomTypeID
WHERE Room.RoomStatus <> 'Maintenance'
AND NOT EXISTS (
    SELECT 1
    FROM Reservation
    WHERE Reservation.RoomID = Room.RoomID
    AND Reservation.ReservationStatus IN
        ('Confirmed', 'Checked In', 'Pending')
    AND Reservation.CheckInDate < '2026-12-04'
    AND Reservation.CheckOutDate > '2026-12-01'
);