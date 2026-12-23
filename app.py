"""Hotel PMS: local portfolio application backed by the original eight tables."""
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
import os
import secrets

import mysql.connector
from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)

from database import db

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
ACTIVE = ("Pending", "Confirmed", "Checked In")
STATUSES = (*ACTIVE, "Checked Out", "Cancelled")
ROOM_STATUSES = ("Available", "Occupied", "Maintenance")

class InputError(ValueError):
    pass

def rows(c, sql, params=()):
    c.execute(sql, params)
    return c.fetchall()

def one(c, sql, params=()):
    c.execute(sql, params)
    return c.fetchone()

def require(value, label, limit=100):
    value = (value or "").strip()
    if not value or len(value) > limit:
        raise InputError(f"{label} is required and must be at most {limit} characters.")
    return value

def positive_id(value):
    try:
        result = int(value)
        if result < 1:
            raise ValueError
        return result
    except (TypeError, ValueError):
        raise InputError("Choose a valid record.")

def dates(start, end):
    try:
        checkin, checkout = date.fromisoformat(start), date.fromisoformat(end)
    except (TypeError, ValueError):
        raise InputError("Choose valid check-in and check-out dates.")
    if checkout <= checkin:
        raise InputError("Check-out must be after check-in.")
    return checkin, checkout

@app.template_filter("money")
def money(value):
    return f"${Decimal(value or 0):,.2f}"

@app.context_processor
def shared():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(32)
    return {"csrf_token": session["csrf"], "today": date.today().isoformat()}

@app.before_request
def verify_csrf():
    if request.method == "POST":
        token = session.get("csrf")
        if not token or not secrets.compare_digest(token, request.form.get("csrf_token", "")):
            abort(400, "Invalid form token. Refresh the page and try again.")

@app.errorhandler(mysql.connector.Error)
def db_error(error):
    app.logger.warning(
    "MySQL error %s: %s",
    error.errno,
    error.msg
)
    return render_template("error.html", message="The database operation could not be completed. Check your connection and permissions."), 503

def fail(exc, endpoint, **kwargs):
    flash(str(exc), "error")
    return redirect(url_for(endpoint, **kwargs))

@app.get("/")
def dashboard():
    with db() as c:
        stats = one(c, """SELECT COUNT(*) AS total_rooms,
            COUNT(CASE WHEN RoomStatus='Available' THEN 1 END) AS available_rooms,
            COUNT(CASE WHEN RoomStatus='Occupied' THEN 1 END) AS occupied_rooms,
            COUNT(CASE WHEN RoomStatus='Maintenance' THEN 1 END) AS maintenance_rooms
            FROM Room""")
        payments = one(c, """SELECT COALESCE(SUM(CASE WHEN PaymentStatus='Paid' THEN Amount ELSE 0 END),0) AS received,
            COALESCE(SUM(CASE WHEN PaymentStatus='Pending' THEN Amount ELSE 0 END),0) AS pending
            FROM Payment""")
        arrivals = rows(c, """SELECT r.ReservationID, r.CheckInDate, r.CheckOutDate, r.ReservationStatus,
            g.FirstName, g.LastName, rm.RoomNumber FROM Reservation r
            JOIN Guest g ON g.GuestID=r.GuestID JOIN Room rm ON rm.RoomID=r.RoomID
            WHERE r.CheckInDate >= %s AND r.ReservationStatus IN ('Pending','Confirmed')
            ORDER BY r.CheckInDate,r.ReservationID LIMIT 8""", (date.today(),))
        breakdown = rows(c, "SELECT ReservationStatus AS label, COUNT(*) AS total FROM Reservation GROUP BY ReservationStatus ORDER BY total DESC")
    return render_template("dashboard.html", stats=stats,payments=payments,arrivals=arrivals,breakdown=breakdown)

@app.get("/rooms")
def rooms():
    q = request.args.get("search","").strip()
    status = request.args.get("status","")
    if status not in ROOM_STATUSES:
        status = ""
    with db() as c:
        items = rows(c, """SELECT r.RoomID,r.RoomNumber,r.Floor,r.RoomStatus,t.TypeName,t.PricePerNight,t.Capacity
            FROM Room r JOIN RoomType t ON r.RoomTypeID=t.RoomTypeID
            WHERE (%s='' OR r.RoomNumber LIKE %s OR t.TypeName LIKE %s)
            AND (%s='' OR r.RoomStatus=%s) ORDER BY r.Floor,r.RoomNumber""",
            (q,f"%{q}%",f"%{q}%",status,status))
    return render_template("rooms.html", rooms=items,search=q,status=status,statuses=ROOM_STATUSES)

@app.post("/rooms/<int:room_id>/status")
def room_status(room_id):
    try:
        target = request.form.get("status")
        if target not in ("Available","Maintenance"):
            raise InputError("Choose Available or Maintenance.")
        with db(write=True) as c:
            room = one(c,"SELECT RoomStatus FROM Room WHERE RoomID=%s FOR UPDATE",(room_id,))
            if not room or room["RoomStatus"] == "Occupied":
                raise InputError("Occupied rooms must be released through check-out.")
            if target == "Maintenance" and one(c, """SELECT ReservationID FROM Reservation WHERE RoomID=%s AND
                (ReservationStatus='Checked In' OR (ReservationStatus IN ('Pending','Confirmed') AND CheckOutDate>%s)) LIMIT 1""",(room_id,date.today())):
                raise InputError("This room has an active or upcoming booking.")
            c.execute("UPDATE Room SET RoomStatus=%s WHERE RoomID=%s",(target,room_id))
        flash("Room status updated.","success")
    except InputError as e:
        return fail(e,"rooms")
    return redirect(url_for("rooms"))

@app.get("/guests")
def guests():
    q=request.args.get("q","").strip()
    with db() as c:
        items=rows(c,"""SELECT g.GuestID,g.FirstName,g.LastName,g.Email,g.Phone,
            COUNT(r.ReservationID) AS bookings FROM Guest g LEFT JOIN Reservation r ON r.GuestID=g.GuestID
            WHERE CONCAT_WS(' ',g.FirstName,g.LastName,g.Email) LIKE %s
            GROUP BY g.GuestID,g.FirstName,g.LastName,g.Email,g.Phone ORDER BY g.LastName,g.FirstName""",(f"%{q}%",))
    return render_template("guests.html",guests=items,q=q)

@app.post("/guests")
def add_guest():
    try:
        first=require(request.form.get("first"),"First name",50)
        last=require(request.form.get("last"),"Last name",50)
        email=require(request.form.get("email"),"Email",100)
        phone=request.form.get("phone","").strip()[:20] or None
        if "@" not in email:
            raise InputError("Enter a valid email address.")
        with db(write=True) as c:
            if one(c,"SELECT GuestID FROM Guest WHERE Email=%s",(email,)):
                raise InputError("A guest with that email already exists.")
            c.execute("INSERT INTO Guest (FirstName,LastName,Email,Phone) VALUES (%s,%s,%s,%s)",(first,last,email,phone))
        flash("Guest added.","success")
    except InputError as e:
        return fail(e,"guests")
    return redirect(url_for("guests"))

BOOKING_SELECT = """SELECT r.ReservationID,r.RoomID,r.GuestID,r.StaffID,
    r.CheckInDate,r.CheckOutDate,r.BookingDate,r.ReservationStatus,
    CONCAT_WS(' ',g.FirstName,g.LastName) AS GuestName, rm.RoomNumber,t.TypeName,t.PricePerNight,
    CONCAT_WS(' ',s.FirstName,s.LastName) AS StaffName,
    DATEDIFF(r.CheckOutDate,r.CheckInDate) AS Nights
    FROM Reservation r JOIN Guest g ON g.GuestID=r.GuestID
    JOIN Room rm ON rm.RoomID=r.RoomID JOIN RoomType t ON t.RoomTypeID=rm.RoomTypeID
    JOIN Staff s ON s.StaffID=r.StaffID"""

@app.get("/reservations")
def reservations():
    q=request.args.get("q","").strip()
    status=request.args.get("status","")
    if status not in STATUSES:
        status=""
    with db() as c:
        items=rows(c,BOOKING_SELECT+""" WHERE (CONCAT_WS(' ',g.FirstName,g.LastName,rm.RoomNumber) LIKE %s)
            AND (%s='' OR r.ReservationStatus=%s) ORDER BY r.CheckInDate DESC,r.ReservationID DESC""",(f"%{q}%",status,status))
    return render_template("reservations.html",items=items,q=q,status=status,statuses=STATUSES)

def ensure_available(c,room_id,checkin,checkout,exclude=0):
    room=one(c,"SELECT RoomStatus FROM Room WHERE RoomID=%s FOR UPDATE",(room_id,))
    if not room:
        raise InputError("Room not found.")
    if room["RoomStatus"] == "Maintenance":
        raise InputError("Room is under maintenance.")
    conflict=one(c,"""SELECT ReservationID FROM Reservation WHERE RoomID=%s AND ReservationID<>%s
        AND ReservationStatus IN ('Pending','Confirmed','Checked In')
        AND CheckInDate < %s AND CheckOutDate > %s LIMIT 1""",(room_id,exclude,checkout,checkin))
    if conflict:
        raise InputError("Room is already reserved for those dates.")
    return room

@app.route("/reservations/new",methods=["GET","POST"])
def new_reservation():
    if request.method == "POST":
        try:
            guest=positive_id(request.form.get("guest"))
            room=positive_id(request.form.get("room"))
            staff=positive_id(request.form.get("staff"))
            start,end=dates(request.form.get("checkin"),request.form.get("checkout"))
            if start < date.today():
                raise InputError("New bookings must start today or later.")
            with db(write=True) as c:
                ensure_available(c,room,start,end)
                if not one(c,"SELECT GuestID FROM Guest WHERE GuestID=%s",(guest,)) or not one(c,"SELECT StaffID FROM Staff WHERE StaffID=%s",(staff,)):
                    raise InputError("Choose an existing guest and staff member.")
                c.execute("""INSERT INTO Reservation (GuestID,RoomID,StaffID,CheckInDate,CheckOutDate,BookingDate,ReservationStatus)
                    VALUES (%s,%s,%s,%s,%s,%s,'Confirmed')""",(guest,room,staff,start,end,date.today()))
                rid=c.lastrowid
            flash("Reservation created.","success")
            return redirect(url_for("reservation_detail",rid=rid))
        except InputError as exc:
            flash(str(exc),"error")
    try:
        start,end=dates(request.args.get("checkin",date.today().isoformat()),request.args.get("checkout",(date.today()+timedelta(days=1)).isoformat()))
    except InputError:
        start,end=date.today(),date.today()+timedelta(days=1)
    with db() as c:
        guests=rows(c,"SELECT GuestID,FirstName,LastName FROM Guest ORDER BY LastName,FirstName")
        staff=rows(c,"SELECT StaffID,FirstName,LastName,Position FROM Staff ORDER BY FirstName")
        rooms=rows(c,"""SELECT rm.RoomID,rm.RoomNumber,t.TypeName,t.PricePerNight FROM Room rm JOIN RoomType t ON rm.RoomTypeID=t.RoomTypeID
            WHERE rm.RoomStatus<>'Maintenance' AND NOT EXISTS (SELECT 1 FROM Reservation r WHERE r.RoomID=rm.RoomID
            AND r.ReservationStatus IN ('Pending','Confirmed','Checked In') AND r.CheckInDate<%s AND r.CheckOutDate>%s)
            ORDER BY rm.RoomNumber""",(end,start))
    return render_template("new_reservation.html",guests=guests,staff=staff,rooms=rooms,start=start,end=end,selected=request.args.get("room", ""))

@app.get("/reservations/<int:rid>")
def reservation_detail(rid):
    with db() as c:
        booking=one(c,BOOKING_SELECT+" WHERE r.ReservationID=%s",(rid,))
        if not booking:
            abort(404)
        payments=rows(c,"SELECT * FROM Payment WHERE ReservationID=%s ORDER BY PaymentDate,PaymentID",(rid,))
        services=rows(c,"""SELECT s.ServiceName,s.ServicePrice,rs.Quantity FROM ReservationService rs
            JOIN Service s ON s.ServiceID=rs.ServiceID WHERE rs.ReservationID=%s ORDER BY s.ServiceName""",(rid,))
        catalog=rows(c,"SELECT ServiceID,ServiceName,ServicePrice FROM Service ORDER BY ServiceName")
    room_cost=booking["PricePerNight"]*booking["Nights"]
    service_cost=sum((s["ServicePrice"]*s["Quantity"] for s in services),Decimal(0))
    received=sum((p["Amount"] for p in payments if p["PaymentStatus"]=="Paid"),Decimal(0))
    return render_template("reservation_detail.html",b=booking,payments=payments,services=services,catalog=catalog,
                           room_cost=room_cost,service_cost=service_cost,received=received,balance=room_cost+service_cost-received)

def locked_booking(c,rid):
    # All room/reservation writes lock the room first, then the reservation.
    lookup=one(c,"SELECT RoomID FROM Reservation WHERE ReservationID=%s",(rid,))
    if not lookup:
        raise InputError("Reservation not found.")
    room=one(c,"SELECT RoomStatus FROM Room WHERE RoomID=%s FOR UPDATE",(lookup["RoomID"],))
    b=one(c,"SELECT * FROM Reservation WHERE ReservationID=%s FOR UPDATE",(rid,))
    if not b or b["RoomID"]!=lookup["RoomID"]:
        raise InputError("Reservation changed; reload and retry.")
    return b,room

@app.post("/reservations/<int:rid>/status")
def booking_status(rid):
    try:
        action=request.form.get("action")
        with db(write=True) as c:
            b,room=locked_booking(c,rid)
            old=b["ReservationStatus"]
            target=None
            if action=="confirm" and old=="Pending":
                ensure_available(c,b["RoomID"],b["CheckInDate"],b["CheckOutDate"],rid)
                target="Confirmed"
            elif action=="cancel" and old in ("Pending","Confirmed"):
                target="Cancelled"
            elif action=="checkin" and old=="Confirmed":
                if not b["CheckInDate"]<=date.today()<b["CheckOutDate"]:
                    raise InputError("Check-in is only allowed during the booking's date range.")
                if room["RoomStatus"]!="Available" or one(c,"SELECT ReservationID FROM Reservation WHERE RoomID=%s AND ReservationStatus='Checked In' AND ReservationID<>%s LIMIT 1",(b["RoomID"],rid)):
                    raise InputError("Room must be available and not already checked in.")
                target="Checked In"
                c.execute("UPDATE Room SET RoomStatus='Occupied' WHERE RoomID=%s",(b["RoomID"],))
            elif action=="checkout" and old=="Checked In":
                target="Checked Out"
                if not one(c,"SELECT ReservationID FROM Reservation WHERE RoomID=%s AND ReservationStatus='Checked In' AND ReservationID<>%s LIMIT 1",(b["RoomID"],rid)):
                    c.execute("UPDATE Room SET RoomStatus='Available' WHERE RoomID=%s",(b["RoomID"],))
            if not target:
                raise InputError("That status change is not allowed.")
            c.execute("UPDATE Reservation SET ReservationStatus=%s WHERE ReservationID=%s",(target,rid))
        flash("Reservation updated.","success")
    except InputError as exc:
        return fail(exc,"reservation_detail",rid=rid)
    return redirect(url_for("reservation_detail",rid=rid))

@app.post("/reservations/<int:rid>/dates")
def edit_dates(rid):
    try:
        start,end=dates(request.form.get("checkin"),request.form.get("checkout"))
        if start<date.today():
            raise InputError("New check-in date must be today or later.")
        with db(write=True) as c:
            b,_=locked_booking(c,rid)
            if b["ReservationStatus"] not in ("Pending","Confirmed"):
                raise InputError("Only pending or confirmed bookings can be rescheduled.")
            ensure_available(c,b["RoomID"],start,end,rid)
            c.execute("UPDATE Reservation SET CheckInDate=%s,CheckOutDate=%s WHERE ReservationID=%s",(start,end,rid))
        flash("Dates updated.","success")
    except InputError as exc:
        return fail(exc,"reservation_detail",rid=rid)
    return redirect(url_for("reservation_detail",rid=rid))

@app.get("/calendar")
def calendar():
    try:
        start=date.fromisoformat(request.args.get("start",date.today().isoformat()))
        end=start+timedelta(days=14)
        prev=start-timedelta(days=14)
    except (ValueError,OverflowError):
        start=date.today();end=start+timedelta(days=14);prev=start-timedelta(days=14)
    days=[start+timedelta(days=i) for i in range(14)]
    with db() as c:
        rooms=rows(c,"SELECT RoomID,RoomNumber,RoomStatus FROM Room ORDER BY RoomNumber")
        bookings=rows(c,BOOKING_SELECT+""" WHERE r.ReservationStatus IN ('Pending','Confirmed','Checked In')
            AND r.CheckInDate<%s AND r.CheckOutDate>%s ORDER BY r.CheckInDate""",(end,start))
    cells={}
    for b in bookings:
        for day in days:
            if b["CheckInDate"]<=day<b["CheckOutDate"]:
                cells.setdefault((b["RoomID"],day),[]).append(b)
    return render_template("calendar.html",rooms=rooms,days=days,cells=cells,start=start,end=end,prev=prev,next_start=end)

@app.get("/payments")
def payments():
    with db() as c:
        items=rows(c,"""SELECT p.*, CONCAT_WS(' ',g.FirstName,g.LastName) AS GuestName
            FROM Payment p JOIN Reservation r ON r.ReservationID=p.ReservationID
            JOIN Guest g ON g.GuestID=r.GuestID ORDER BY PaymentDate DESC,PaymentID DESC""")
    return render_template("payments.html",items=items)

@app.post("/reservations/<int:rid>/payments")
def add_payment(rid):
    try:
        try:
            amount=Decimal(request.form.get("amount",""))
            if not amount.is_finite() or amount<=0 or amount>Decimal("99999999.99") or amount!=amount.quantize(Decimal(".01")):
                raise ValueError
        except (InvalidOperation,ValueError):
            raise InputError("Enter a positive amount with up to two decimal places.")
        method=request.form.get("method")
        status=request.form.get("status")
        if method not in ("Cash","Credit Card","Debit Card","Bank Transfer") or status not in ("Paid","Pending"):
            raise InputError("Choose a valid method and status.")
        with db(write=True) as c:
            b=one(c,"SELECT ReservationStatus FROM Reservation WHERE ReservationID=%s FOR UPDATE",(rid,))
            if not b or b["ReservationStatus"]=="Cancelled":
                raise InputError("Cannot record a payment for this reservation.")
            c.execute("INSERT INTO Payment (ReservationID,Amount,PaymentDate,PaymentMethod,PaymentStatus) VALUES (%s,%s,%s,%s,%s)",(rid,amount,date.today(),method,status))
        flash("Payment record saved. No payment was processed.","success")
    except InputError as exc:
        return fail(exc,"reservation_detail",rid=rid)
    return redirect(url_for("reservation_detail",rid=rid))

@app.post("/payments/<int:pid>/paid")
def mark_paid(pid):
    with db(write=True) as c:
        payment=one(c,"SELECT ReservationID,PaymentStatus FROM Payment WHERE PaymentID=%s FOR UPDATE",(pid,))
        if not payment or payment["PaymentStatus"]!="Pending":
            flash("Only pending payments can be marked paid.","error")
        else:
            c.execute("UPDATE Payment SET PaymentStatus='Paid',PaymentDate=%s WHERE PaymentID=%s",(date.today(),pid))
            flash("Payment marked paid.","success")
    return redirect(url_for("payments"))

@app.post("/reservations/<int:rid>/services")
def add_service(rid):
    try:
        service=positive_id(request.form.get("service"))
        quantity=positive_id(request.form.get("quantity"))
        if quantity>100:
            raise InputError("Quantity must be between 1 and 100.")
        with db(write=True) as c:
            b=one(c,"SELECT ReservationStatus FROM Reservation WHERE ReservationID=%s FOR UPDATE",(rid,))
            if not b or b["ReservationStatus"] not in ACTIVE:
                raise InputError("Services may only be added to active reservations.")
            if not one(c,"SELECT ServiceID FROM Service WHERE ServiceID=%s",(service,)):
                raise InputError("Choose an existing service.")
            c.execute("""INSERT INTO ReservationService (ReservationID,ServiceID,Quantity) VALUES (%s,%s,%s)
                ON DUPLICATE KEY UPDATE Quantity=Quantity+%s""",(rid,service,quantity,quantity))
        flash("Service added.","success")
    except InputError as exc:
        return fail(exc,"reservation_detail",rid=rid)
    return redirect(url_for("reservation_detail",rid=rid))

@app.get("/services")
def services():
    with db() as c:
        items=rows(c,"SELECT * FROM Service ORDER BY ServiceName")
    return render_template("services.html",items=items)

@app.get("/staff")
def staff():
    with db() as c:
        items=rows(c,"""SELECT s.StaffID,s.FirstName,s.LastName,s.Position,s.Email,COUNT(r.ReservationID) AS bookings
            FROM Staff s LEFT JOIN Reservation r ON s.StaffID=r.StaffID
            GROUP BY s.StaffID,s.FirstName,s.LastName,s.Position,s.Email ORDER BY s.FirstName""")
    return render_template("staff.html",items=items)

@app.get("/reports")
def reports():
    with db() as c:
        months=rows(c,"""SELECT DATE_FORMAT(PaymentDate,'%Y-%m') AS month, SUM(Amount) AS total
            FROM Payment WHERE PaymentStatus='Paid' GROUP BY DATE_FORMAT(PaymentDate,'%Y-%m') ORDER BY month""")
        service_totals=rows(c,"""SELECT s.ServiceName,COALESCE(SUM(CASE WHEN r.ReservationStatus<>'Cancelled' THEN rs.Quantity ELSE 0 END),0) AS quantity,
            COALESCE(SUM(CASE WHEN r.ReservationStatus<>'Cancelled' THEN rs.Quantity*s.ServicePrice ELSE 0 END),0) AS total
            FROM Service s LEFT JOIN ReservationService rs ON rs.ServiceID=s.ServiceID LEFT JOIN Reservation r ON r.ReservationID=rs.ReservationID
            GROUP BY s.ServiceID,s.ServiceName ORDER BY total DESC""")
        status=rows(c,"SELECT ReservationStatus AS label,COUNT(*) AS total FROM Reservation GROUP BY ReservationStatus ORDER BY total DESC")
    return render_template("reports.html",months=months,service_totals=service_totals,breakdown=status,max_month=max((x["total"] for x in months),default=1) or 1)
