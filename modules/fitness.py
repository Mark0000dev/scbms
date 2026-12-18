"""
Fitness Instructor module
Owner: Maxim Kalinin (TP082468)
Files: classes.txt, registrations.txt (main); reads members.txt.
"""
from common import file_handler as fh
from common import validation as v

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MAX_CAPACITY = 50


# ---------- INTERFACE (other modules call these - don't rename) ----------
def count_registered(class_id):
    """Number of registrations for this class."""
    registrations = fh.read_records("registrations")

    count = 0

    for registration in registrations:
        if registration["class_id"] == class_id:
            count += 1

    return count


def register_member_for_class(member_id, class_id):
    """Checks: class exists & active, membership active (not expired), not already
    registered, count_registered < capacity (Fitness class capacity checking).
    Saves to registrations.txt (attendance = 'pending'). Returns reg_id or None.
    Used by this module AND member.py."""
    from modules import membership  # imported here to avoid circular imports

    # Find class
    fitness_class = fh.find_by_id("classes", class_id)

    if fitness_class is None:
        print("Class not found.")
        return None

    if fitness_class["status"] != "active":
        print("This class is not active.")
        return None

    # Find member
    member = fh.find_by_id("members", member_id)

    if member is None:
        print("Member not found.")
        return None

    # Membership expiry validation
    if not membership.is_membership_active(member_id):
        print("Membership is not active or has expired.")
        return None

    # Check duplicate registration
    registrations = fh.read_records("registrations")

    for registration in registrations:
        if (registration["member_id"] == member_id
                and registration["class_id"] == class_id):
            print("Member is already registered.")
            return None

    # Check class capacity
    if count_registered(class_id) >= int(fitness_class["capacity"]):
        print("Class is full.")
        return None

    # Create registration
    reg_id = fh.generate_id("registrations")

    new_registration = {
        "reg_id": reg_id,
        "class_id": class_id,
        "member_id": member_id,
        "reg_date": v.today(),
        "attendance": "pending"
    }

    fh.append_record("registrations", new_registration)

    print("Member registered successfully! Registration ID:", reg_id)

    return reg_id


def remove_registration(reg_id):
    """Delete a registration. Return True/False. Used by this module AND member.py."""
    registrations = fh.read_records("registrations")

    for registration in registrations:
        if registration["reg_id"] == reg_id:

            registrations.remove(registration)

            fh.write_records("registrations", registrations)

            return True

    return False


# ---------- MENU ACTIONS ----------
def add_class(user):
    name = v.get_text("Enter class name: ")
    day = v.get_choice("Choose day: ", DAYS)
    time = v.get_choice("Choose time: ", v.TIME_SLOTS)
    capacity = v.get_int("Enter capacity: ", 1, MAX_CAPACITY)

    class_id = fh.generate_id("classes")
    instructor_id = user["user_id"]

    new_class = {
        "class_id": class_id,
        "name": name,
        "instructor_id": instructor_id,
        "day": day,
        "time_slot": time,
        "capacity": capacity,
        "status": "active"
    }

    fh.append_record("classes", new_class)

    print("Fitness class", class_id, "added successfully!")


def register_member_menu(user):
    member_id = v.get_text("Enter member ID: ").upper()
    class_id = v.get_text("Enter class ID: ").upper()

    result = register_member_for_class(member_id, class_id)

    if result is None:
        print("Registration failed.")
        return False
    return True


def record_attendance(user):
    reg_id = v.get_text("Enter registration ID: ").upper()

    registration = fh.find_by_id("registrations", reg_id)

    if registration is None:
        print("Registration not found.")
        return

    attendance = v.get_choice("Choose status: ", ["present", "absent"])

    registrations = fh.read_records("registrations")

    for item in registrations:
        if item["reg_id"] == reg_id:
            item["attendance"] = attendance

    fh.write_records("registrations", registrations)

    print("Attendance updated successfully!")


def view_classes(user):
    classes = fh.read_records("classes")

    if not classes:
        print("No fitness classes found.")
        return

    for fitness_class in classes:
        registered = count_registered(fitness_class["class_id"])

        print(
            f"{fitness_class['class_id']} - {fitness_class['name']} | "
            f"{fitness_class['day']} | {fitness_class['time_slot']} | "
            f"{registered}/{fitness_class['capacity']} registered | "
            f"{fitness_class['status']}"
        )


def view_participants(user):
    class_id = v.get_text("Enter class ID: ").upper()

    fitness_class = fh.find_by_id("classes", class_id)

    if fitness_class is None:
        print("Class not found.")
        return

    registrations = fh.read_records("registrations")
    count = 0

    for registration in registrations:
        if registration["class_id"] == class_id:
            count += 1
            member = fh.find_by_id("members", registration["member_id"])
            if member is None:
                name = registration["member_id"] + " (member not found)"
            else:
                name = member["name"]
            print(f"{registration['reg_id']} | {name} - {registration['attendance']}")

    if count == 0:
        print("No participants registered for this class.")


def update_class(user):
    class_id = v.get_text("Enter class ID: ").upper()

    fitness_class = fh.find_by_id("classes", class_id)

    if fitness_class is None:
        print("Class not found.")
        return False

    new_day = v.get_choice("Choose day: ", DAYS)
    new_time = v.get_choice("Choose time: ", v.TIME_SLOTS)
    new_capacity = v.get_int("Enter capacity: ", 1, MAX_CAPACITY)

    registered = count_registered(class_id)

    if new_capacity < registered:
        print("Capacity cannot be less than registered participants.")
        return False

    classes = fh.read_records("classes")

    for item in classes:
        if item["class_id"] == class_id:
            item["day"] = new_day
            item["time_slot"] = new_time
            item["capacity"] = new_capacity

    fh.write_records("classes", classes)

    print("Fitness class updated successfully!")
    return True


def delete_class(user):
    class_id = v.get_text("Enter class ID: ").upper()

    fitness_class = fh.find_by_id("classes", class_id)

    if fitness_class is None:
        print("Class not found.")
        return False

    registered = count_registered(class_id)

    if registered > 0:
        print("Cannot delete class with registered participants.")
        return False

    classes = fh.read_records("classes")

    for item in classes:
        if item["class_id"] == class_id:
            classes.remove(item)
            fh.write_records("classes", classes)
            print("Class deleted successfully.")
            return True

    return False


def remove_member_from_class(user):
    member_id = v.get_text("Enter member ID: ").upper()
    class_id = v.get_text("Enter class ID: ").upper()

    registrations = fh.read_records("registrations")

    for registration in registrations:
        if (registration["member_id"] == member_id
                and registration["class_id"] == class_id):
            remove_registration(registration["reg_id"])
            print("Member removed from class successfully!")
            return

    print("Registration not found.")


def attendance_report(user):
    classes = fh.read_records("classes")
    registrations = fh.read_records("registrations")

    if not classes:
        print("No fitness classes found.")
        return

    for fitness_class in classes:
        registered = count_registered(fitness_class["class_id"])

        present = 0
        absent = 0

        for registration in registrations:
            if registration["class_id"] == fitness_class["class_id"]:

                if registration["attendance"] == "present":
                    present += 1

                elif registration["attendance"] == "absent":
                    absent += 1

        if registered > 0:
            attendance_rate = (present / registered) * 100
        else:
            attendance_rate = 0

        print(f"\nClass: {fitness_class['name']}")
        print(f"Registered: {registered}")
        print(f"Present: {present}")
        print(f"Absent: {absent}")
        print(f"Attendance rate: {attendance_rate:.1f}%")


def menu(user):
    actions = {
        "1": ("Add fitness class", add_class),
        "2": ("Register member for class", register_member_menu),
        "3": ("Record attendance", record_attendance),
        "4": ("View classes", view_classes),
        "5": ("View participants", view_participants),
        "6": ("Update class", update_class),
        "7": ("Delete class", delete_class),
        "8": ("Remove member from class", remove_member_from_class),
        "9": ("Participation & attendance report", attendance_report),
    }
    while True:
        print("\n--- Fitness Instructor ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Logout")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice in actions:
            actions[choice][1](user)
            v.pause()
        else:
            print("Invalid choice.")
