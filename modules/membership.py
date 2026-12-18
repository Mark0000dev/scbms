"""
Membership Officer module
Owner: Arazmyrat Atajykov (TP190160)
Files: members.txt (main), users.txt (member login accounts).
"""
from common import file_handler as fh
from common import validation as v
from datetime import datetime, timedelta
from modules import booking

PLANS = {"Monthly": 30, "Quarterly": 90, "Yearly": 365}  # plan -> days


# ---------- INTERFACE (other modules call these - implement FIRST, don't rename) ----------
def is_membership_active(member_id):
    """Return True if member exists, status == 'active' and expiry_date >= today.
    Used by booking.py, fitness.py, member.py (Membership expiry validation)."""
    member = fh.find_by_id("members", member_id)
    if member is None:
        return False
    if member["status"] != "active":
        return False
    expiry_date = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date()
    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    return expiry_date >= today_date


# ---------- CREATE ----------
def register_member():
    """TODO: ask name, phone, email, plan (PLANS). start_date = today,
    expiry_date = start + PLANS[plan] days, status = active.
    Also create login in users.txt (role 'member', linked_id = member_id)."""
    start_date_obj = datetime.strptime(v.today(), "%Y-%m-%d").date()
    while True:
        name = input("Enter full name: ").strip()
        allowed = all(ch.isalpha() or ch.isspace() or ch in "-'" for ch in name)
        has_letter = any(ch.isalpha() for ch in name)
        if allowed and has_letter:
            break
        print("Invalid name. Enter a real name using letters.")
    while True:
        phone = input("Enter phone number: ").strip()
        phone_ok = all(ch.isdigit() or ch in "+- " for ch in phone)
        digit_count = sum(1 for ch in phone if ch.isdigit())
        if phone_ok and 7 <= digit_count <= 15:
            break
        print("Invalid phone number. Enter between 7 and 15 digits.")
    while True:
        email = input("Enter email: ").strip()
        if " " in email:
            print("Email cannot have spaces.")
            continue

        if email.count("@") != 1:
            print("Email must have one @ symbol.")
            continue
        existing_members = fh.read_records("members")
        email_taken = any(m["email"].lower() == email.lower() for m in existing_members)
        if email_taken:
            print("Email is already registered. Enter a different email.")
            continue


        before_at, after_at = email.split("@")

        if before_at == "" or "." not in after_at:
            print("Invalid email. Example: araz@gmail.com")
            continue
        break
    while True:
        print("Available plans:")
        for plan_name in PLANS:
            print("-", plan_name)

        plan = input("Enter plan: ").strip().title()
        if plan in PLANS:
            break
        print("Invalid plan. Try again.")
    duration_days = PLANS[plan]
    expiry_date_obj = start_date_obj + timedelta(days=duration_days)

    start_date = start_date_obj.strftime("%Y-%m-%d")
    expiry_date = expiry_date_obj.strftime("%Y-%m-%d")
    status = "active"
    member_id = fh.generate_id("members")

    member_record = {
        "member_id": member_id,
        "name": name,
        "phone": phone,
        "email": email,
        "plan": plan,
        "start_date": start_date,
        "expiry_date": expiry_date,
        "status": status,
    }
    fh.append_record("members", member_record)

    username = email
    while True:
        password = input("Enter password for member account: ").strip()
        if password != "":
            break
        print("Password cannot be empty. Try again.")
    user_id = fh.generate_id("users")

    user_record = {
        "user_id": user_id,
        "username": username,
        "password": password,
        "role": "member",
        "linked_id": member_id,
    }
    fh.append_record("users", user_record)

    print("Member registered. ID:", member_id, "| User ID:", user_id)



# ---------- READ ----------
def view_members():
    members = fh.read_records("members")
    if len(members) == 0:
        print("No members registered yet.")
        return

    print(
        f"\n{'ID':<6} {'Name':<20} {'Phone':<15} {'Email':<24} "
        f"{'Plan':<10} {'Start':<10} {'Expiry':<10} {'Status':<8}"
    )
    print("-" * 108)
    for m in members:
        print(
            f"{m['member_id']:<6} "
            f"{m['name']:<20} "
            f"{m['phone']:<15} "
            f"{m['email']:<24} "
            f"{m['plan']:<10} "
            f"{m['start_date']:<10} "
            f"{m['expiry_date']:<10} "
            f"{m['status']:<8}"
        )



def search_member():
    """Search by id / name / phone."""
    query = input("Enter member ID, name, or phone to search: ").strip().lower()
    if query == "":
        print("Search input cannot be empty.")
        return

    members = fh.read_records("members")
    matches = []
    for m in members:
        if (
            query == m["member_id"].lower()
            or query in m["name"].lower()
            or query in m["phone"].lower()
        ):
            matches.append(m)

    if len(matches) == 0:
        print("No matching members found.")
        return

    print(
        f"\n{'ID':<6} {'Name':<20} {'Phone':<15} {'Email':<24} "
        f"{'Plan':<10} {'Start':<10} {'Expiry':<10} {'Status':<8}"
    )
    print("-" * 108)
    for m in matches:
        print(
            f"{m['member_id']:<6} "
            f"{m['name']:<20} "
            f"{m['phone']:<15} "
            f"{m['email']:<24} "
            f"{m['plan']:<10} "
            f"{m['start_date']:<10} "
            f"{m['expiry_date']:<10} "
            f"{m['status']:<8}"
        )



# ---------- UPDATE ----------
def update_member():
    """Change phone / email / plan."""
    member_id = input("Enter member ID to update: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return

    print(f"Updating {target['name']} ({target['member_id']}) - Current plan: {target['plan']}")
    print("1. Phone")
    print("2. Email")
    print("3. Plan")
    field_choice = input("Choose field to update: ").strip()

    if field_choice == "1":
        while True:
            phone = input("Enter new phone number: ").strip()
            phone_ok = all(ch.isdigit() or ch in "+- " for ch in phone)
            digit_count = sum(1 for ch in phone if ch.isdigit())
            if phone_ok and 7 <= digit_count <= 15:
                target["phone"] = phone
                break
            print("Invalid phone number. Enter between 7 and 15 digits.")

    elif field_choice == "2":
        while True:
            email = input("Enter new email: ").strip()
            if " " in email:
                print("Email cannot have spaces.")
                continue
            if email.count("@") != 1:
                print("Email must have one @ symbol.")
                continue
            before_at, after_at = email.split("@")
            if before_at == "" or "." not in after_at:
                print("Invalid email. Example: araz@gmail.com")
                continue
            email_taken = any(
                m["email"].lower() == email.lower() and m["member_id"] != target["member_id"]
                for m in members
            )
            if email_taken:
                print("Email is already registered. Enter a different email.")
                continue
            target["email"] = email
            break

    elif field_choice == "3":
        while True:
            print("Available plans:")
            for plan_name in PLANS:
                print("-", plan_name)
            plan = input("Enter new plan: ").strip().title()
            if plan in PLANS:
                target["plan"] = plan
                old_expiry = datetime.strptime(target["expiry_date"], "%Y-%m-%d").date()
                today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
                base_date = max(today_date, old_expiry)
                new_expiry = base_date + timedelta(days=PLANS[plan])
                target["expiry_date"] = new_expiry.strftime("%Y-%m-%d")
                break
            print("Invalid plan. Try again.")

    else:
        print("Invalid choice.")
        return

    fh.write_records("members", members)
    print("Member updated successfully.")


def renew_membership():
    """Extend expiry_date by plan days (from max(today, old expiry)), status = active."""
    member_id = input("Enter member ID to renew: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return

    print(
        f"Renewing {target['name']} ({target['member_id']}) - "
        f"Current plan: {target['plan']}, Expiry: {target['expiry_date']}"
    )
    while True:
        print("Available plans:")
        for plan_name in PLANS:
            print("-", plan_name)
        plan = input("Enter plan (or press Enter to keep current): ").strip().title()
        if plan == "":
            plan = target["plan"]
        if plan in PLANS:
            break
        print("Invalid plan. Try again.")

    old_expiry = datetime.strptime(target["expiry_date"], "%Y-%m-%d").date()
    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    base_date = max(today_date, old_expiry)
    new_expiry = base_date + timedelta(days=PLANS[plan])

    target["plan"] = plan
    target["expiry_date"] = new_expiry.strftime("%Y-%m-%d")
    target["status"] = "active"

    fh.write_records("members", members)
    print(f"Membership renewed. New expiry date: {target['expiry_date']}")



# ---------- DELETE ----------
def deactivate_member():
    """BLOCK if booking.has_active_bookings(member_id=...) is True.
    Otherwise set status = 'inactive'."""
    member_id = input("Enter member ID to deactivate: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return
    
    if target["status"] == "inactive":
        print(f"Member {target['member_id']} is already inactive.")
        return


    if booking.has_active_bookings(member_id=target["member_id"]):
        print("Cannot deactivate member: active bookings exist.")
        return

    target["status"] = "inactive"
    fh.write_records("members", members)
    print(f"Member {target['member_id']} set to inactive.")



# ---------- REPORT ----------
def membership_report():
    """List active members, expired members, and members expiring in next 7 days."""
    members = fh.read_records("members")
    if len(members) == 0:
        print("No members registered yet.")
        return

    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    cutoff_date = today_date + timedelta(days=7)

    active_members = []
    expired_members = []
    expiring_soon = []

    for m in members:
        expiry_date = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date()
        is_active = m["status"] == "active" and expiry_date >= today_date

        if is_active:
            active_members.append(m)
            if today_date <= expiry_date <= cutoff_date:
                expiring_soon.append(m)
        elif expiry_date < today_date or m["status"] != "active":
            expired_members.append(m)

    print(f"\n=== Active Members ({len(active_members)}) ===")
    if len(active_members) == 0:
        print("None")
    else:
        for m in active_members:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")

    print(f"\n=== Expiring in Next 7 Days ({len(expiring_soon)}) ===")
    if len(expiring_soon) == 0:
        print("None")
    else:
        for m in expiring_soon:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")

    print(f"\n=== Expired Members ({len(expired_members)}) ===")
    if len(expired_members) == 0:
        print("None")
    else:
        for m in expired_members:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")



def menu(user):
    actions = {
        "1": ("Register new member", register_member),
        "2": ("View members", view_members),
        "3": ("Search member", search_member),
        "4": ("Update member info", update_member),
        "5": ("Renew membership", renew_membership),
        "6": ("Deactivate / delete member", deactivate_member),
        "7": ("Active & expiring membership report", membership_report),
    }
    while True:
        print("\n--- Membership Officer ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Logout")
        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice in actions:
            actions[choice][1]()
            v.pause()
        else:
            print("Invalid choice.")
