from fastapi import FastAPI, HTTPException, Query, status, Response
from pydantic import BaseModel
from typing import Optional, Literal
app = FastAPI()
desks = [
    {"id": 1, "desk_number": "DSK-A-01", "zone": "Zone A - Quiet Space", "price_per_day": 150000.0, "status": "AVAILABLE"},
    {"id": 2, "desk_number": "DSK-B-02", "zone": "Zone B - Creative", "price_per_day": 200000.0, "status": "AVAILABLE"},
    {"id": 3, "desk_number": "DSK-C-03", "zone": "Zone C - Panoramic", "price_per_day": 250000.0, "status": "MAINTENANCE"}
]
bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]
class Desk(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float
    status: Literal["AVAILABLE", "UNAVAILABLE", "MAINTENANCE"]
class Booking(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: Literal["PENDING", "PAID", "CANCELLED"]
@app.post("/desks", status_code=status.HTTP_201_CREATED)
def create_desk(desk: Desk):
    if desk.price_per_day <= 0:
        raise HTTPException(status_code=400, detail="Price must be greater than 0")
    for item in desks:
        if item["desk_number"] == desk.desk_number:
            raise HTTPException(status_code=400, detail="Desk number already exists")
    new_desk = {
        "id": len(desks) + 1,
        "desk_number": desk.desk_number,
        "zone": desk.zone,
        "price_per_day": desk.price_per_day,
        "status": desk.status
    }
    desks.append(new_desk)
    return {
        "message": "Create desk successfully",
        "data": new_desk
    }
@app.get("/desks")
def get_desks(
    zone_keyword: Optional[str] = Query(None),
    max_price: Optional[float] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status")
):
    result = []
    for desk in desks:
        if zone_keyword:
            if zone_keyword.lower() not in desk["zone"].lower():
                continue
        if max_price is not None:
            if desk["price_per_day"] > max_price:
                continue
        if status_filter:
            if desk["status"] != status_filter:
                continue
        result.append(desk)
    return {
        "message": "Desk list",
        "data": result
    }
@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):
    for desk in desks:
        if desk["id"] == desk_id:
            return {
                "message": "Desk found",
                "data": desk
            }
    raise HTTPException(status_code=404, detail="Desk not found")
@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, desk: Desk):
    if desk.price_per_day <= 0:
        raise HTTPException(status_code=400, detail="Price must be greater than 0")
    for item in desks:
        if item["desk_number"] == desk.desk_number and item["id"] != desk_id:
            raise HTTPException(status_code=400, detail="Desk number already exists")
    for item in desks:
        if item["id"] == desk_id:
            item["desk_number"] = desk.desk_number
            item["zone"] = desk.zone
            item["price_per_day"] = desk.price_per_day
            item["status"] = desk.status
            return {
                "message": "Update desk successfully",
                "data": item
            }
    raise HTTPException(status_code=404, detail="Desk not found")
@app.delete("/desks/{desk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_desk(desk_id: int):
    for desk in desks:
        if desk["id"] == desk_id:
            desks.remove(desk)
            return Response(status_code=status.HTTP_204_NO_CONTENT)
    raise HTTPException(status_code=404, detail="Desk not found")
@app.post("/bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: Booking):
    desk = None
    for item in desks:
        if item["id"] == booking.desk_id:
            desk = item
            break
    if desk is None:
        raise HTTPException(status_code=404, detail="Desk not found")
    if desk["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Desk is not available")
    for item in bookings:
        if (
            item["desk_id"] == booking.desk_id
            and item["booking_date"] == booking.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="This desk has already been booked on this date"
            )
    new_id = 1
    if len(bookings) > 0:
        new_id = max(item["id"] for item in bookings) + 1
    new_booking = {
        "id": new_id,
        "desk_id": booking.desk_id,
        "customer_name": booking.customer_name,
        "booking_date": booking.booking_date,
        "payment_status": booking.payment_status
    }
    bookings.append(new_booking)
    return {
        "message": "Create booking successfully",
        "data": new_booking
    }
@app.get("/bookings")
def get_bookings():
    return {
        "message": "Booking list",
        "data": bookings
    }