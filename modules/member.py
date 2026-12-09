"""
Member (self-service) module
Owner: Liyaqat Rafiq Lone (TP194752)

ActiveLife Sports Centre
Booking Management System
"""

from datetime import datetime, date, timedelta
from pathlib import Path
from common import file_handler as fh
from common import validation as v
from modules import fitness


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_records(name):
    return fh.read_records(name)


def find_record(records, field, value):
    for record in records:
        if record.get(field) == value:
            return record
    return None


def parse_date(value):
    for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"]:
        try:
            return datetime.strptime(value, fmt).date()
        except (ValueError, TypeError):
            continue
    return None


def parse_time(slot):
    start = slot.split("-")[0].strip().upper()
    start = start.replace(" ", "")

    for fmt in ["%H:%M", "%I%p", "%I:%M%p"]:
        try:
            return datetime.strptime(start, fmt).time()
        except ValueError:
            continue

    return None


def is_upcoming(day, slot):
    activity_date = parse_date(day)
    activity_time = parse_time(slot)

    if activity_date is None or activity_time is None:
        return False

    activity = datetime.combine(
        activity_date, activity_time
    )

    return activity > datetime.now()


def is_cancelled(record):
    return record.get("status", "").lower() in [
        "cancelled", "canceled"
    ]


def active_facilities():
    facilities = get_records("facilities")

    return [
        facility for facility in facilities
        if facility["status"].lower() == "active"
    ]


def active_classes():
    classes = get_records("classes")

    return [
        item for item in classes
        if item["status"].lower() == "active"
    ]


# ==========================================
# MEMBERSHIP EXPIRY VALIDATION
# ==========================================

def validate_membership(member_id, activity_date):
    member = fh.find_by_id("members", member_id)

    if member is None:
        print("Member not found.")
        return False

    if member["status"].lower() != "active":
        print("Your membership is not active.")
        return False

    expiry = (
        member.get("expiry_date")
        or member.get("expiry")
        or member.get("membership_expiry")
        or member.get("end_date")
        or member.get("expiration_date")
        or member.get("membership_expiry_date")
    )

    expiry_date = parse_date(expiry)

    if expiry_date is None:
        print("Unable to verify membership expiry date.")
        return False

    if expiry_date < date.today():
        print("Your membership has expired.")
        return False

    if expiry_date < activity_date:
        print("Membership expires before this activity.")
        return False

    return True


# ==========================================
# SHARED BOOKING RECORD FORMAT
# ==========================================

def booking_date_of(record):
    return record.get(
        "date", record.get("booking_date", "")
    )


def booking_slot_of(record):
    return record.get(
        "time_slot", record.get("slot", "")
    )


def get_bookings():
    records = get_records("bookings")

    # Do not overwrite incompatible booking records.
    for record in records:
        if (
            "booking_id" not in record
            or "member_id" not in record
            or "facility_id" not in record
            or "status" not in record
            or parse_date(booking_date_of(record)) is None
            or parse_time(booking_slot_of(record)) is None
        ):
            raise ValueError(
                "Incompatible booking-file format. "
                "Please check bookings.txt with the team."
            )

    return records


def booking_fields(records):
    if records:
        return list(records[0].keys())

    path = (
        Path(__file__).resolve().parent.parent
        / "data" / "bookings.txt"
    )

    if path.exists():
        with open(path, "r", encoding="utf-8") as file:
            header = file.readline().strip().split("|")

        if "booking_id" in header:
            return header

    # Expected standard booking fields.
    return [
        "booking_id", "member_id", "facility_id",
        "date", "time_slot", "status"
    ]


# ==========================================
# FACILITY AVAILABILITY AND DOUBLE BOOKING
# ==========================================

def is_slot_available(facility_id, day, slot,
                      exclude_id=None):

    bookings = get_bookings()

    for record in bookings:

        if record["booking_id"] == exclude_id:
            continue

        if is_cancelled(record):
            continue

        if (
            record["facility_id"] == facility_id
            and parse_date(booking_date_of(record))
            == parse_date(day)
            and parse_time(booking_slot_of(record))
            == parse_time(slot)
        ):
            return False

    return True


def choose_facility():
    facilities = active_facilities()

    if not facilities:
        print("No active facilities available.")
        return None

    print("\n===== AVAILABLE FACILITIES =====")

    for facility in facilities:
        print(
            facility["facility_id"],
            "-",
            facility["name"]
        )

    facility_id = input(
        "Enter facility ID: "
    ).strip().upper()

    selected = find_record(
        facilities, "facility_id", facility_id
    )

    if selected is None:
        print("Invalid facility ID.")
        return None

    return selected


def choose_slot():
    slots = v.TIME_SLOTS

    print("\n===== AVAILABLE TIME SLOTS =====")

    for index, slot in enumerate(slots, 1):
        print(f"{index}. {slot}")

    choice = input("Choose time slot number: ").strip()

    if not choice.isdigit():
        print("Invalid choice.")
        return None

    number = int(choice)

    if number < 1 or number > len(slots):
        print("Invalid time slot.")
        return None

    return slots[number - 1]


def choose_date_and_slot():
    day = input(
        "Enter date (YYYY-MM-DD): "
    ).strip()

    selected_date = parse_date(day)

    if selected_date is None:
        print("Invalid date.")
        return None, None

    day = selected_date.isoformat()

    slot = choose_slot()

    if slot is None:
        return None, None

    if not is_upcoming(day, slot):
        print("Please select a future date and time.")
        return None, None

    return day, slot


# ==========================================
# CREATE: FACILITY BOOKING
# ==========================================

def make_booking(member_id):
    print("\n===== MAKE FACILITY BOOKING =====")

    facility = choose_facility()

    if facility is None:
        return

    day, slot = choose_date_and_slot()

    if day is None:
        return

    if not validate_membership(
        member_id, parse_date(day)
    ):
        return

    facility_id = facility["facility_id"]

    if not is_slot_available(facility_id, day, slot):
        print("This facility is already booked.")
        return

    bookings = get_bookings()
    fields = booking_fields(bookings)

    date_field = (
        "date" if "date" in fields else "booking_date"
    )

    slot_field = (
        "time_slot" if "time_slot" in fields else "slot"
    )

    required = {
        "booking_id", "member_id", "facility_id",
        date_field, slot_field, "status"
    }

    if not required.issubset(fields):
        print("Unsupported booking record format.")
        return

    booking_id = fh.generate_id("bookings")

    values = {
        "booking_id": booking_id,
        "member_id": member_id,
        "facility_id": facility_id,
        date_field: day,
        slot_field: slot,
        "status": "confirmed",
        "created_by": member_id,
        "created_date": date.today().isoformat()
    }

    if any(field not in values for field in fields):
        print("Unrecognised booking fields. Booking not saved.")
        return

    new_booking = {
        field: values[field] for field in fields
    }

    fh.append_record("bookings", new_booking)

    print("\nBooking created successfully!")
    print("Booking ID:", booking_id)
    print("Facility:", facility["name"])
    print("Date:", day)
    print("Time:", slot)


# ==========================================
# FITNESS CLASS SCHEDULE
# ==========================================

def next_class_date(fitness_class):
    weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    day = fitness_class["day"].title()

    if day not in weekdays:
        return None

    today = date.today()
    target = weekdays.index(day)

    days_ahead = (target - today.weekday()) % 7

    class_date = today + timedelta(days=days_ahead)

    class_time = parse_time(fitness_class["time_slot"])

    if class_time is None:
        return None

    activity = datetime.combine(class_date, class_time)

    if activity <= datetime.now():
        class_date += timedelta(days=7)

    return class_date


def display_classes():
    classes = active_classes()

    print("\n===== AVAILABLE FITNESS CLASSES =====")

    if not classes:
        print("No active fitness classes.")
        return []

    for item in classes:

        registered = fitness.count_registered(
            item["class_id"]
        )

        capacity = int(item["capacity"])
        remaining = max(0, capacity - registered)

        print("\nClass ID:", item["class_id"])
        print("Class Name:", item["name"])
        print("Day:", item["day"])
        print("Time:", item["time_slot"])
        print("Capacity:", capacity)
        print("Available Places:", remaining)

        if remaining > 0:
            print("Status: AVAILABLE")
        else:
            print("Status: FULL")

    return classes


# ==========================================
# CREATE: FITNESS CLASS REGISTRATION
# ==========================================

def register_class(member_id):
    classes = display_classes()

    if not classes:
        return

    class_id = input(
        "\nEnter class ID: "
    ).strip().upper()

    selected = find_record(
        classes, "class_id", class_id
    )

    if selected is None:
        print("Invalid class ID.")
        return

    class_date = next_class_date(selected)

    if class_date is None:
        print("Invalid class schedule.")
        return

    if not validate_membership(member_id, class_date):
        return

    # Reuse the Fitness module's capacity and
    # duplicate-registration checks.

    fitness.register_member_for_class(
        member_id, class_id
    )


# ==========================================
# READ: FACILITIES AND FITNESS CLASSES
# ==========================================

def view_facilities_and_classes(member_id):

    print("\n===== ACTIVE FACILITIES =====")

    facilities = active_facilities()

    for facility in facilities:
        print(
            facility["facility_id"],
            "-",
            facility["name"]
        )

    if not facilities:
        print("No active facilities.")

    else:
        facility_id = input(
            "\nEnter facility ID to check availability "
            "(Enter to skip): "
        ).strip().upper()

        if facility_id:

            selected = find_record(
                facilities, "facility_id", facility_id
            )

            if selected is None:
                print("Invalid facility ID.")

            else:
                day, slot = choose_date_and_slot()

                if day is not None:

                    if is_slot_available(
                        facility_id, day, slot
                    ):
                        print("Facility is available.")
                    else:
                        print("Facility is already booked.")

    display_classes()


# ==========================================
# VIEW PERSONAL UPCOMING BOOKINGS
# ==========================================

def get_my_upcoming_bookings(member_id):
    bookings = get_bookings()
    facilities = get_records("facilities")
    personal = []

    print("\n===== MY UPCOMING BOOKINGS =====")

    for record in bookings:

        if record["member_id"] != member_id:
            continue

        if is_cancelled(record):
            continue

        day = booking_date_of(record)
        slot = booking_slot_of(record)

        if not is_upcoming(day, slot):
            continue

        personal.append(record)

        facility = find_record(
            facilities,
            "facility_id",
            record["facility_id"]
        )

        name = record["facility_id"]

        if facility:
            name = facility["name"]

        print(
            record["booking_id"],
            "|", name,
            "|", day,
            "|", slot
        )

    if not personal:
        print("No upcoming bookings found.")

    return personal


# ==========================================
# UPDATE: OWN UPCOMING BOOKING
# ==========================================

def update_my_booking(member_id):
    personal = get_my_upcoming_bookings(member_id)

    if not personal:
        return

    booking_id = input(
        "Enter booking ID to update: "
    ).strip().upper()

    selected = find_record(
        personal, "booking_id", booking_id
    )

    if selected is None:
        print("Booking not found or access denied.")
        return

    new_day, new_slot = choose_date_and_slot()

    if new_day is None:
        return

    if not validate_membership(
        member_id, parse_date(new_day)
    ):
        return

    if not is_slot_available(
        selected["facility_id"],
        new_day,
        new_slot,
        booking_id
    ):
        print("Facility is already booked.")
        return

    bookings = get_bookings()

    for record in bookings:

        if (
            record["booking_id"] == booking_id
            and record["member_id"] == member_id
            and not is_cancelled(record)
            and is_upcoming(
                booking_date_of(record),
                booking_slot_of(record)
            )
        ):

            if "date" in record:
                record["date"] = new_day
            else:
                record["booking_date"] = new_day

            if "time_slot" in record:
                record["time_slot"] = new_slot
            else:
                record["slot"] = new_slot

            fh.write_records("bookings", bookings)

            print("Booking updated successfully!")
            return

    print("Booking no longer available for updating.")


# ==========================================
# UPDATE: CONTACT DETAILS
# ==========================================

def update_contact(member_id):
    members = get_records("members")

    member = find_record(
        members, "member_id", member_id
    )

    if member is None:
        print("Member not found.")
        return

    print("\n===== UPDATE CONTACT DETAILS =====")
    print("Name:", member["name"])
    print("Current Phone:", member["phone"])
    print("Current Email:", member["email"])

    phone = input(
        "Enter new phone (Enter to keep): "
    ).strip()

    email = input(
        "Enter new email (Enter to keep): "
    ).strip()

    if phone:
        if not phone.isdigit() or not 7 <= len(phone) <= 15:
            print("Invalid phone number.")
            return

    if email:
        if (
            email.count("@") != 1
            or "." not in email.split("@")[-1]
            or not email.split("@")[0]
            or " " in email
        ):
            print("Invalid email address.")
            return

    if phone:
        member["phone"] = phone

    if email:
        member["email"] = email

    if not phone and not email:
        print("No changes made.")
        return

    fh.write_records("members", members)

    print("Contact details updated successfully!")


# ==========================================
# DELETE: CANCEL OWN FACILITY BOOKING
# ==========================================

def cancel_my_booking(member_id):

    personal = get_my_upcoming_bookings(member_id)

    if not personal:
        return

    booking_id = input(
        "Enter booking ID to cancel: "
    ).strip().upper()

    selected = find_record(
        personal, "booking_id", booking_id
    )

    if selected is None:
        print("Booking not found or access denied.")
        return

    confirm = input(
        "Confirm cancellation (Y/N): "
    ).strip().upper()

    if confirm != "Y":
        print("Cancellation aborted.")
        return

    bookings = get_bookings()

    for record in bookings:

        if (
            record["booking_id"] == booking_id
            and record["member_id"] == member_id
            and not is_cancelled(record)
            and is_upcoming(
                booking_date_of(record),
                booking_slot_of(record)
            )
        ):

            record["status"] = "cancelled"

            fh.write_records("bookings", bookings)

            print("Booking cancelled successfully!")
            return

    print("Booking no longer available for cancellation.")


# ==========================================
# DELETE: CANCEL FITNESS CLASS REGISTRATION
# ==========================================

def cancel_my_registration(member_id):

    registrations = get_records("registrations")
    classes = get_records("classes")

    personal = []

    print("\n===== MY CLASS REGISTRATIONS =====")

    for registration in registrations:

        if registration["member_id"] != member_id:
            continue

        if registration["attendance"] != "pending":
            continue

        fitness_class = find_record(
            classes,
            "class_id",
            registration["class_id"]
        )

        if (
            fitness_class is not None
            and fitness_class["status"] == "active"
            and next_class_date(fitness_class) is not None
        ):
            personal.append(registration)

            print(
                registration["reg_id"],
                "|", fitness_class["name"],
                "|", fitness_class["day"],
                "|", fitness_class["time_slot"]
            )

    if not personal:
        print("No cancellable class registrations.")
        return

    reg_id = input(
        "Enter registration ID to cancel: "
    ).strip().upper()

    selected = find_record(
        personal, "reg_id", reg_id
    )

    if selected is None:
        print("Registration not found or access denied.")
        return

    confirm = input(
        "Confirm cancellation (Y/N): "
    ).strip().upper()

    if confirm != "Y":
        print("Cancellation aborted.")
        return

    # Fitness module accepts registration ID only.

    if fitness.remove_registration(reg_id):
        print("Class registration cancelled successfully!")
    else:
        print("Cancellation failed.")


# ==========================================
# REPORT: PERSONAL HISTORY
# ==========================================

def my_history(member_id):

    member = fh.find_by_id("members", member_id)

    bookings = get_bookings()
    registrations = get_records("registrations")
    facilities = get_records("facilities")
    classes = get_records("classes")

    print("\n========================================")
    print("        PERSONAL HISTORY REPORT")
    print("========================================")

    if member:
        print("Member Name:", member["name"])

    print("Member ID:", member_id)

    total_bookings = 0
    total_classes = 0

    print("\n===== FACILITY BOOKING HISTORY =====")

    for record in bookings:

        if record["member_id"] != member_id:
            continue

        total_bookings += 1

        facility = find_record(
            facilities,
            "facility_id",
            record["facility_id"]
        )

        name = record["facility_id"]

        if facility:
            name = facility["name"]

        print("\nBooking ID:", record["booking_id"])
        print("Facility:", name)
        print("Date:", booking_date_of(record))
        print("Time:", booking_slot_of(record))
        print("Status:", record["status"])

    if total_bookings == 0:
        print("No booking history found.")

    print("\n===== FITNESS CLASS HISTORY =====")

    for registration in registrations:

        if registration["member_id"] != member_id:
            continue

        total_classes += 1

        fitness_class = find_record(
            classes,
            "class_id",
            registration["class_id"]
        )

        print("\nRegistration ID:", registration["reg_id"])

        if fitness_class:
            print("Class:", fitness_class["name"])
            print("Day:", fitness_class["day"])
            print("Time:", fitness_class["time_slot"])

        print(
            "Registration Date:",
            registration.get("reg_date", "Unknown")
        )

        print("Attendance:", registration["attendance"])

    if total_classes == 0:
        print("No class history found.")

    print("\n===== REPORT SUMMARY =====")
    print("Total Facility Bookings:", total_bookings)
    print("Total Class Registrations:", total_classes)


# ==========================================
# MAIN MEMBER MENU
# ==========================================

def menu(user):

    member_id = user["linked_id"]

    actions = {
        "1": ("Book a facility", make_booking),
        "2": ("Register for a fitness class", register_class),
        "3": ("View facilities & classes",
              view_facilities_and_classes),
        "4": ("Update my booking", update_my_booking),
        "5": ("Update my contact details", update_contact),
        "6": ("Cancel my booking", cancel_my_booking),
        "7": ("Cancel class registration",
              cancel_my_registration),
        "8": ("My booking & class history", my_history)
    }

    while True:

        print("\n========================================")
        print("       ACTIVELIFE SPORTS CENTRE")
        print("             MEMBER AREA")
        print("========================================")
        print("Welcome,", user["username"].title())
        print("Member ID:", member_id)
        print("========================================")

        for key, (label, _) in actions.items():
            print(f"{key}. {label}")

        print("0. Logout")
        print("========================================")

        choice = input("Choose: ").strip()

        if choice == "0":
            print("Logged out successfully.")
            return

        if choice in actions:

            try:
                actions[choice][1](member_id)

            except (ValueError, KeyError, OSError) as error:
                print("Unable to complete operation:", error)

            v.pause()

        else:
            print("Invalid choice. Please try again.")
