# Not Completed



from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
#from datetime import date, time
from datetime import date as Date, time as Time


app = FastAPI()


class Reservation(BaseModel):
    name: str = Field(..., min_length=1)
    phone_number: str = Field(..., max_length=15)
    guests: int = Field(..., gt=0)
    occasion: Optional[str]
    reserv_date: Date = Field(..., description="YYYY-MM-DD")
    reserv_time: Time = Field(..., description="HH:MM:SS")
    
    
#reservation_list: List[Reservation] = []

reservation_list = [
    Reservation(name="Alice Johnson",  phone_number="9876543210", guests=2, occasion="Anniversary", reserv_date="2025-06-01", reserv_time="19:00"),
    Reservation(name="Bob Smith",      phone_number="9123456789", guests=4, occasion="Birthday",    reserv_date="2025-06-02", reserv_time="20:00"),
    Reservation(name="Carol White",    phone_number="9988776655", guests=1, occasion=None,           reserv_date="2025-06-03", reserv_time="12:30"),
    Reservation(name="David Brown",    phone_number="9001122334", guests=6, occasion="Wedding",      reserv_date="2025-06-04", reserv_time="18:00"),
    Reservation(name="Eva Green",      phone_number="9871234560", guests=3, occasion="Date Night",   reserv_date="2025-06-05", reserv_time="21:00"),
    Reservation(name="Frank Miller",   phone_number="9765432109", guests=5, occasion=None,           reserv_date="2025-06-06", reserv_time="13:00"),
    Reservation(name="Grace Lee",      phone_number="9654321098", guests=2, occasion="Graduation",   reserv_date="2025-06-07", reserv_time="19:30"),
    Reservation(name="Henry Wilson",   phone_number="9543210987", guests=8, occasion="Farewell",     reserv_date="2025-06-08", reserv_time="20:30"),
    Reservation(name="Isla Moore",     phone_number="9432109876", guests=2, occasion=None,           reserv_date="2025-06-09", reserv_time="11:00"),
    Reservation(name="Jack Taylor",    phone_number="9321098765", guests=4, occasion="Promotion",    reserv_date="2025-06-10", reserv_time="14:00"),
    Reservation(name="Karen Davis",    phone_number="9210987654", guests=3, occasion="Birthday",     reserv_date="2025-06-11", reserv_time="17:00"),
    Reservation(name="Liam Anderson",  phone_number="9109876543", guests=7, occasion=None,           reserv_date="2025-06-12", reserv_time="22:00"),
]
    

class GetReservationResponse(BaseModel):
    name: str
    guests: int
    occasion: Optional[str]
    reserv_date: Date
    reserv_time: Time


#Helper function:-  Returns (index, reservation) or raises 404
def find_reservation_by_date(dt: Date):
    for i, v in enumerate(reservation_list):
        if v.reserv_date == dt:
            return i, v
        
    raise HTTPException(status_code=404, detail=f"No reservation found for date {dt}")


@app.get("/", status_code=200)
def welcome():
    return "Welcome Optimised User"


@app.get("/reservations", status_code=200, response_model=List[GetReservationResponse])
def get_all_reservations(
    limit: int = Query(default=10, ge=1, description="Number of reservations to return"),
    offset: int = Query(default=0, ge=0, description="Number of reservations to skip")
):
    return reservation_list[offset : offset + limit]


@app.get("/reservations/{r_date}", status_code=200, response_model=GetReservationResponse)
def get_single_reservation_by_date(r_date: Date):
    _, reservation = find_reservation_by_date(r_date)
    return reservation



class PostReservationResponse(BaseModel):
    message: str
    Details: GetReservationResponse


reservation_keys: set = set()

reservation_keys = {
    (r.phone_number, r.reserv_date, r.reserv_time)
    for r in reservation_list
}


@app.post("/reservations", status_code=201, response_model=PostReservationResponse)
def create_reservation(addReservation: Reservation):
    
    # for existing in reservation_list:
    #     if (existing.phone_number == addReservation.phone_number and 
    #         existing.reserv_date == addReservation.reserv_date and 
    #         existing.reserv_time == addReservation.reserv_time):
    #         raise HTTPException(status_code=409, detail="Reservation already exists for this phone, date and time.")
    
    new_key = (addReservation.phone_number, addReservation.reserv_date, addReservation.reserv_time)
    
    if new_key in reservation_keys:
        raise HTTPException(status_code=409, detail="Reservation already exists.")    
    
    reservation_list.append(addReservation)
    reservation_keys.add(new_key)
    return {"message": "Reservation successful", "Details": addReservation}



@app.put("/reservations/{r_date}", status_code=200, response_model=PostReservationResponse)
def update_reservation(r_date: Date, update_data: Reservation):
    i, _ = find_reservation_by_date(r_date)
    reservation_list[i] = update_data
    return {"message": "Reservation Updated", "Details": reservation_list[i]}
    
    

@app.patch("/reservations/{r_date}", status_code=200, response_model=PostReservationResponse)
def partial_update_reservation(r_date: Date,
                    new_date: Optional[Date] = None,      
                    r_name: Optional[str] = None, 
                    r_time: Optional[Date] = None, 
                    r_guest: Optional[int] = None,
                ):
    i,v = find_reservation_by_date(r_date)
    # update_data = v.model_copy(update={
    #     "reserv_date":  new_date    if new_date     is not None else v.reserv_date,
    #     "name":         r_name      if r_name       is not None else v.name,
    #     "guests":       r_guest     if r_guest      is not None else v.guests,
    #     "reserv_time":  r_time      if r_time       is not None else v.reserv_time,
    #     })
            
    #2nd approach:-
    changes = {}
            
    if new_date   is not None: changes["reserv_date"] = new_date
    if r_name     is not None: changes["name"]         = r_name
    if r_guest    is not None: changes["guests"]        = r_guest
    if r_time     is not None: changes["reserv_time"]   = r_time
    #if r_occasion is not None: changes["occasion"]      = r_occasion
            
    update_data = v.model_copy(update=changes)
            
    reservation_list[i] = update_data
            
    return {"message": "Reservation Updated", "Details": reservation_list[i]}



@app.delete("/reservations/{r_date}", status_code=204)
def cancel_reservation(r_date: Date):
    i, _ = find_reservation_by_date(r_date)
    del reservation_list[i]
    return None