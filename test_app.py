"""Offline smoke tests. Mocked cursor; no connection to or changes in MySQL."""
import unittest
from contextlib import contextmanager
from datetime import date,timedelta
from decimal import Decimal
from unittest.mock import patch
import app as module

D=date.today()
ROOM={"RoomID":1,"RoomNumber":"101","RoomStatus":"Available","Floor":1,"TypeName":"Standard","PricePerNight":Decimal("80.00"),"Capacity":2}
BOOK={"ReservationID":1,"RoomID":1,"GuestID":1,"StaffID":1,"CheckInDate":D,"CheckOutDate":D+timedelta(days=2),"BookingDate":D,"ReservationStatus":"Confirmed","GuestName":"Demo Guest","RoomNumber":"101","TypeName":"Standard","PricePerNight":Decimal("80.00"),"StaffName":"Demo Staff","Nights":2,"FirstName":"Demo","LastName":"Guest"}
GUEST={"GuestID":1,"FirstName":"Demo","LastName":"Guest","Email":"guest@example.com","Phone":None,"bookings":1}
STAFF={"StaffID":1,"FirstName":"Demo","LastName":"Staff","Position":"Receptionist","Email":"staff@example.com","bookings":1}
PAY={"PaymentID":1,"ReservationID":1,"Amount":Decimal("80"),"PaymentDate":D,"PaymentMethod":"Cash","PaymentStatus":"Paid","GuestName":"Demo Guest"}
SERVICE={"ServiceID":1,"ServiceName":"Breakfast","ServicePrice":Decimal("20"),"Quantity":2,"Description":"Breakfast","quantity":2,"total":Decimal("40")}

class FakeCursor:
    def __init__(self,conflict=False):
        self.results=[];self.lastrowid=42;self.conflict=conflict;self.statements=[]
    def execute(self,sql,params=()):
        q=" ".join(sql.split());self.statements.append((q,params))
        if q.startswith(("INSERT","UPDATE")): self.results=[]
        elif "AS total_rooms" in q: self.results=[{"total_rooms":10,"available_rooms":6,"occupied_rooms":3,"maintenance_rooms":1}]
        elif "AS received" in q: self.results=[{"received":Decimal("4520"),"pending":Decimal("600")}]
        elif "GROUP BY ReservationStatus" in q: self.results=[{"label":"Confirmed","total":2}]
        elif "DATE_FORMAT" in q: self.results=[{"month":"2026-12","total":Decimal("4520")}]
        elif "SELECT ReservationID FROM Reservation WHERE RoomID" in q: self.results=[{"ReservationID":9}] if self.conflict else []
        elif "FROM Reservation r JOIN Guest" in q or "FROM Reservation r JOIN Guest" in q.replace(" "," "): self.results=[BOOK]
        elif "AS GuestName" in q and "FROM Payment" in q: self.results=[PAY]
        elif "FROM Reservation" in q and "Guest" in q and "JOIN" in q: self.results=[BOOK]
        elif "FROM Payment" in q: self.results=[PAY]
        elif "FROM ReservationService" in q or "FROM Service" in q: self.results=[SERVICE]
        elif "FROM Guest" in q: self.results=[GUEST]
        elif "FROM Staff" in q: self.results=[STAFF]
        elif "FROM Room" in q: self.results=[ROOM]
        elif "FROM Reservation" in q: self.results=[BOOK]
        else: raise AssertionError(q)
    def fetchone(self): return self.results[0] if self.results else None
    def fetchall(self): return self.results

class AppTest(unittest.TestCase):
    def setUp(self):
        self.cursor=FakeCursor()
        @contextmanager
        def fake_db(write=False):
            yield self.cursor
        self.patch=patch.object(module,"db",fake_db);self.patch.start()
        module.app.config.update(TESTING=True)
        self.client=module.app.test_client()
    def tearDown(self): self.patch.stop()
    def test_pages(self):
        for path in ["/","/rooms","/rooms?search=101&status=Available","/guests","/reservations","/reservations/new","/reservations/1","/calendar","/payments","/services","/staff","/reports"]:
            with self.subTest(path=path):
                resp=self.client.get(path)
                self.assertEqual(resp.status_code,200)
                self.assertIn(b"Hotel PMS",resp.data)
    def test_validation(self):
        with self.assertRaises(module.InputError): module.dates("2026-12-23","2026-12-23")
        with self.assertRaises(module.InputError): module.positive_id(-1)
    def test_conflict(self):
        self.cursor.conflict=True
        with self.assertRaises(module.InputError):
            module.ensure_available(self.cursor,1,D,D+timedelta(days=1))
    def test_booking_post(self):
        with self.client.session_transaction() as sess: sess["csrf"]="test"
        response=self.client.post("/reservations/new",data={"csrf_token":"test","guest":"1","room":"1","staff":"1","checkin":D.isoformat(),"checkout":(D+timedelta(days=1)).isoformat()})
        self.assertEqual(response.status_code,302)
        self.assertTrue(response.location.endswith("/reservations/42"))
        self.assertTrue(any(q.startswith("INSERT INTO Reservation") for q,p in self.cursor.statements))
    def test_post_rejects_missing_csrf(self):
        self.assertEqual(self.client.post("/rooms/1/status",data={"status":"Maintenance"}).status_code,400)

if __name__=="__main__": unittest.main()
