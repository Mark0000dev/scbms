"""
Fitness Instructor module
Owner: Maxim Kalinin (TP082468)
Files: classes.txt, registrations.txt (main); reads members.txt.
"""
from project_python import file_handler as fh
from project_python import validation as v

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


# ---------- INTERFACE (other modules call these - implement FIRST, don't rename) ----------
def count_registered(class_id):
    registrations = fh.read_records("registrations")

    count = 0

    for registration in registrations:
        if registration["class_id"] == class_id:
            count += 1

    return count
    """Number of registrations for this class."""
    # TODO
    return 0


def register_member_for_class(member_id, class_id):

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

    if member["status"] != "active":
        print("Membership is not active.")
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

    print("Member registered successfully!")

    return reg_id
    """Checks: class exists & active, membership active, not already registered,
    count_registered < capacity (Fitness class capacity checking).
    Save to registrations.txt (attendance = 'pending'). Return reg_id or None.
    Used by this module AND member.py."""
    # TODO
    print("TODO: register_member_for_class")
    return None


def remove_registration(reg_id):

    registrations = fh.read_records("registrations")

    for registration in registrations:
        if registration["reg_id"] == reg_id:

            registrations.remove(registration)

            fh.write_records("registrations", registrations)

            return True

    return False
    """Delete a registration. Return True/False. Used by this module AND member.py."""
    # TODO
    print("TODO: remove_registration")
    return False


# ---------- MENU ACTIONS ----------
def add_class(user):
    name = v.get_text("Enter class name: ")
    day = v.get_choice("Choose day: ", DAYS)
    time = v.get_choice("Choose time: ", v.TIME_SLOTS)
    capacity = v.get_int("Enter capacity: ", 1)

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

    print("Fitness class added successfully!")
    """TODO: name, day (DAYS), time slot (v.TIME_SLOTS), capacity; instructor_id = user['user_id']."""
    print("TODO: add_class")


def register_member_menu(user):
    member_id = v.get_text("Enter member ID: ")
    class_id = v.get_text("Enter class ID: ")

    result = register_member_for_class(member_id, class_id)

    if result is None:
        print("Registration failed.")
        return False
    else:
        print(f"Registration successful! Registration ID: {result}")
    return True
    print("TODO: ask member id + class id -> register_member_for_class")


def record_attendance(user):
    reg_id = v.get_text("Enter registration ID: ")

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
    """TODO: pick class, for each registration set attendance present/absent."""
    print("TODO: record_attendance")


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
    """TODO: list classes with 'registered / capacity'."""
    print("TODO: view_classes")


def view_participants(user):
    class_id = v.get_text("Enter class ID: ")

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
            print(f"{member['name']} - {registration['attendance']}")

    if count == 0:
        print("No participants registered for this class.")
    print("TODO: view_participants of a class")


def update_class(user):
    class_id = v.get_text("Enter class ID: ")

    fitness_class = fh.find_by_id("classes", class_id)

    if fitness_class is None:
        print("Class not found.")
        return False

    new_day = v.get_choice("Choose day: ", DAYS)
    new_time = v.get_choice("Choose time: ", v.TIME_SLOTS)
    new_capacity = v.get_int("Enter capacity: ", 1)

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
    """TODO: change day / time / capacity (capacity can't go below count_registered)."""
    print("TODO: update_class")


def delete_class(user):
    class_id = v.get_text("Enter class ID: ")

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
    """TODO: BLOCK if count_registered(class_id) > 0."""
    print("TODO: delete_class")


def remove_member_from_class(user):
    member_id = v.get_text("Enter member ID: ")
    class_id = v.get_text("Enter class ID: ")

    registrations = fh.read_records("registrations")
    removed = False

    for registration in registrations:
        if (registration["member_id"] == member_id
                and registration["class_id"] == class_id):
            registrations.remove(registration)
            removed = True
            break

    if removed:
        fh.write_records("registrations", registrations)
        print("Member removed from class successfully!")
    else:
        print("Registration not found.")
    print("TODO: remove_member_from_class -> remove_registration")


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
    """TODO: per class: registered, present, absent, attendance %."""
    print("TODO: attendance_report")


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
