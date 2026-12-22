"""
Booking Officer module
Owner: Vepa Garayev (TP194657)
Files: bookings.txt (main); reads facilities.txt, members.txt.
bookings.txt: booking_id|member_id|facility_id|date|time_slot|status   (status: booked / cancelled)
"""
from common import file_handler as fh
from common import validation as v
from datetime import datetime

BOOKING_FIELDS = ["booking_id", "member_id", "facility_id", "date", "time_slot", "status"]


# ---------- INTERFACE (other modules call these - don't rename) ----------
def is_slot_available(facility_id, date, time_slot, exclude_id=None):    # Returns True if the facility is active and has no 'booked' booking for the same date + time slot. (Automatic availability checking + double booking prevention.)
    """True if the facility is active and has no 'booked' booking for the same date + time slot.
    (Automatic availability checking + double booking prevention.)"""
    facility = fh.find_by_id("facilities", facility_id)
    if facility is None or facility["status"] != "active":
        return False
    for b in fh.read_records("bookings"):
        if b["booking_id"] == exclude_id:
            continue
        if (b["status"] == "booked" and b["facility_id"] == facility_id
                and b["date"] == date and b["time_slot"] == time_slot):
            return False
    return True


def has_active_bookings(member_id=None, facility_id=None):    # Returns True if this member or facility has a 'booked' booking from today onwards. Used by admin.delete_facility and membership.deactivate_member.
    """True if this member or facility has a 'booked' booking from today onwards.
    Used by admin.delete_facility and membership.deactivate_member."""
    today = v.today()
    for b in fh.read_records("bookings"):
        if b["status"] != "booked" or b["date"] < today:
            continue
        if member_id is not None and b["member_id"] == member_id:
            return True
        if facility_id is not None and b["facility_id"] == facility_id:
            return True
    return False


# ---------- helpers ----------
def choose_facility():    # Shows active facilities and returns the chosen facility_id, or None.
    """Show active facilities and return the chosen facility_id, or None."""
    facilities = []
    for f in fh.read_records("facilities"):
        if f["status"] == "active":
            facilities.append(f)
    if len(facilities) == 0:
        print("No active facilities.")
        return None
    v.print_table(facilities, ["facility_id", "name", "type", "rate_per_hour"])
    facility_id = v.get_text("Facility ID: ").upper()
    for f in facilities:
        if f["facility_id"] == facility_id:
            return facility_id
    print("Facility not found or not active.")
    return None


def ask_future_date():  # Asks user for a date and returns it if it is today or in the future, otherwise None.
    date = v.get_date("Date")
    if date < v.today():
        print("Date cannot be in the past.")
        return None
    return date


def find_booked(booking_id, bookings):    # Returns the booking with the given booking_id if it is 'booked', otherwise None.
    for b in bookings:
        if b["booking_id"] == booking_id and b["status"] == "booked":
            return b
    return None


# ---------- CREATE ----------
def create_booking(user):     # Creates a new booking (adds a record to bookings.txt). Called from menu(). Books are read from bookings.txt, facilities from facilities.txt.
    print("\n[Process facility booking]")
    from modules import membership  # imported here to avoid circular imports

    member_id = v.get_text("Member ID: ").upper()
    if fh.find_by_id("members", member_id) is None:
        print("Member not found.")
        return
    if not membership.is_membership_active(member_id):
        print("Membership is not active or has expired.")
        return

    facility_id = choose_facility()
    if facility_id is None:
        return
    date = ask_future_date()
    if date is None:
        return
    time_slot = v.get_choice("Time slot: ", v.TIME_SLOTS)
    selected_slot = time_slot.split('-')[0]

    if (date == v.today()) and (selected_slot <= datetime.now().strftime("%H:%M")):
        print('This facility has already passed. Please choose a later time.')
        return

    if not is_slot_available(facility_id, date, time_slot):
        print("This facility is already booked for the selected date and time.")
        return

    new_booking = {
        "booking_id": fh.generate_id("bookings"),
        "member_id": member_id,
        "facility_id": facility_id,
        "date": date,
        "time_slot": time_slot,
        "status": "booked",
    }
    fh.append_record("bookings", new_booking)
    print("Booking", new_booking["booking_id"], "created successfully.")


# ---------- READ ----------
def read_bookings():   # Shows all bookings (booked and cancelled).
    print("\n[All bookings]")
    v.print_table(fh.read_records("bookings"), BOOKING_FIELDS)


def view_availability():   # Shows availability of a facility for a given date.
    print("\n[Facility availability]")
    facility_id = choose_facility()
    if facility_id is None:
        return
    date = v.get_date("Date")
    print(f"\nAvailability of {facility_id} on {date}:")
    for slot in v.TIME_SLOTS:
        if is_slot_available(facility_id, date, slot):
            print(" ", slot, "FREE")
        else:
            print(" ", slot, "BOOKED")


def search_bookings():    # Searches bookings by member ID, facility ID or date.
    print("\n[Search bookings]")
    keyword = v.get_text("Member ID, facility ID or date: ").upper()
    results = []
    for b in fh.read_records("bookings"):
        if keyword in (b["member_id"], b["facility_id"], b["date"], b["booking_id"]):
            results.append(b)
    v.print_table(results, BOOKING_FIELDS)


# ---------- UPDATE ----------
def update_booking(user):   # Updates a booking which was already made (changes date and/or time slot).
    print("\n[Update booking]")
    bookings = fh.read_records("bookings")
    booked = []
    for b in bookings:
        if b["status"] == "booked":
            booked.append(b)
    v.print_table(booked, BOOKING_FIELDS)
    if len(booked) == 0:
        return

    booking = find_booked(v.get_text("Booking ID: ").upper(), bookings)
    if booking is None:
        print("Booking not found.")
        return

    new_date = ask_future_date()
    if new_date is None:
        return
    new_slot = v.get_choice("New time slot: ", v.TIME_SLOTS)
    selected_slot = new_slot.split('-')[0]

    if (new_date == v.today()) and (selected_slot <= datetime.now().strftime("%H:%M")):
        print('This facility has already passed. Please choose a later time.')
        return

    if not is_slot_available(booking["facility_id"], new_date, new_slot, booking["booking_id"]):
        print("This facility is already booked for the selected date and time.")
        return

    booking["date"] = new_date
    booking["time_slot"] = new_slot
    fh.write_records("bookings", bookings)
    print("Booking", booking["booking_id"], "updated successfully.")


# ---------- DELETE ----------
def delete_booking():     # Cancels a booking (sets status to 'cancelled'). Called from menu(). Books are read from bookings.txt, facilities from facilities.txt.
    print("\n[Cancel booking]")
    bookings = fh.read_records("bookings")
    booking = find_booked(v.get_text("Booking ID: ").upper(), bookings)
    if booking is None:
        print("Booking not found or already cancelled.")
        return
    if not v.confirm("Cancel booking " + booking["booking_id"] + "?"):
        print("Booking cancellation aborted.")
        return
    booking["status"] = "cancelled"  # time slot becomes free again
    fh.write_records("bookings", bookings)
    print("Booking cancelled. The time slot is now free.")


# ---------- REPORT ----------
def booking_report():     # Shows booking report by facility and by date (booked only). Called from menu(). Books are read from bookings.txt, facilities from facilities.txt.
    bookings = fh.read_records("bookings")
    print("\n========== BOOKING REPORT ==========")

    print("\nBy facility:")
    rows = []
    for f in fh.read_records("facilities"):
        booked = cancelled = 0
        for b in bookings:
            if b["facility_id"] == f["facility_id"]:
                if b["status"] == "booked":
                    booked += 1
                else:
                    cancelled += 1
        rows.append({"facility": f["name"], "booked": booked, "cancelled": cancelled})
    v.print_table(rows, ["facility", "booked", "cancelled"])

    print("\nBy date (booked only):")
    dates = {}
    for b in bookings:
        if b["status"] == "booked":
            dates[b["date"]] = dates.get(b["date"], 0) + 1
    rows = []
    for date in sorted(dates):
        rows.append({"date": date, "bookings": dates[date]})
    v.print_table(rows, ["date", "bookings"])


def menu(user):             # Menu page. Asks a customer to choose an option and calls the corresponding function.
    actions = {
        "1": ("Process facility booking", create_booking),
        "2": ("View all bookings", read_bookings),
        "3": ("View facility availability", view_availability),
        "4": ("Search bookings", search_bookings),
        "5": ("Update booking", update_booking),
        "6": ("Cancel booking", delete_booking),
        "7": ("Booking report (facility / date)", booking_report),
    }
    while True:
        print("\n--- Booking Officer ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Logout")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice in actions:
            if choice in ("1", "5"):
                actions[choice][1](user)
            else:
                actions[choice][1]()
            v.pause()
        else:
            print("Invalid choice.")
