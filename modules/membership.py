"""
Membership Officer module
Owner: Arazmyrat Atajykov (TP190160)
Files: members.txt (main), users.txt (member login accounts).
"""
from common import file_handler as fh
from common import validation as v
from datetime import datetime, timedelta
from modules import booking

# Subscription plans mapped to their duration in days
PLANS = {"Monthly": 30, "Quarterly": 90, "Yearly": 365}


# ---------- INTERFACE (other modules call these - implement FIRST, don't rename) ----------
def is_membership_active(member_id):
    """Return True if member exists, status == 'active' and expiry_date >= today.
    Used by booking.py, fitness.py, member.py (Membership expiry validation)."""
    # Step 1: Find the member record by ID
    member = fh.find_by_id("members", member_id)
    if member is None:
        return False

    # Step 2: Check if the account status is active
    if member["status"] != "active":
        return False

    # Step 3: Convert string dates to date objects and compare expiry against today
    expiry_date = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date()
    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    return expiry_date >= today_date


# ---------- CREATE ----------
def register_member():
    """Register a new member in members.txt and create a linked member login in users.txt."""
    # Get today's date as the starting date for the membership
    start_date_obj = datetime.strptime(v.today(), "%Y-%m-%d").date()

    # Step 1: Validate full name (letters, spaces, hyphens, apostrophes; must have at least one letter)
    while True:
        name = input("Enter full name: ").strip()
        allowed = all(ch.isalpha() or ch.isspace() or ch in "-'" for ch in name)
        has_letter = any(ch.isalpha() for ch in name)
        if allowed and has_letter:
            break
        print("Invalid name. Enter a real name using letters.")

    # Step 2: Validate phone number (7 to 15 digits; allows '+', '-', and spaces)
    while True:
        phone = input("Enter phone number: ").strip()
        phone_ok = all(ch.isdigit() or ch in "+- " for ch in phone)
        digit_count = sum(1 for ch in phone if ch.isdigit())
        if phone_ok and 7 <= digit_count <= 15:
            break
        print("Invalid phone number. Enter between 7 and 15 digits.")

    # Step 3: Validate email format and make sure it is not already registered
    while True:
        email = input("Enter email: ").strip()
        if " " in email:
            print("Email cannot have spaces.")
            continue

        if email.count("@") != 1:
            print("Email must have one @ symbol.")
            continue

        # Check uniqueness against existing members
        existing_members = fh.read_records("members")
        email_taken = any(m["email"].lower() == email.lower() for m in existing_members)
        if email_taken:
            print("Email is already registered. Enter a different email.")
            continue

        # Ensure non-empty text before '@' and a domain containing '.' after '@'
        before_at, after_at = email.split("@")
        if before_at == "" or "." not in after_at:
            print("Invalid email. Example: araz@gmail.com")
            continue
        break

    # Step 4: Ask user to choose a valid plan from PLANS
    while True:
        print("Available plans:")
        for plan_name in PLANS:
            print("-", plan_name)

        plan = input("Enter plan: ").strip().title()
        if plan in PLANS:
            break
        print("Invalid plan. Try again.")

    # Step 5: Calculate expiry date based on selected plan duration
    duration_days = PLANS[plan]
    expiry_date_obj = start_date_obj + timedelta(days=duration_days)

    # Convert date objects to YYYY-MM-DD strings for file storage
    start_date = start_date_obj.strftime("%Y-%m-%d")
    expiry_date = expiry_date_obj.strftime("%Y-%m-%d")
    status = "active"
    member_id = fh.generate_id("members")

    # Step 6: Save new member record to members.txt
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

    # Step 7: Create linked member login account in users.txt (username = email)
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
    """Display all registered members in a formatted table."""
    members = fh.read_records("members")

    # Handle empty file case
    if len(members) == 0:
        print("No members registered yet.")
        return

    # Print table header with fixed column widths
    print(
        f"\n{'ID':<6} {'Name':<20} {'Phone':<15} {'Email':<24} "
        f"{'Plan':<10} {'Start':<10} {'Expiry':<10} {'Status':<8}"
    )
    print("-" * 108)

    # Print each member row aligned with header columns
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
    """Search members by exact ID or partial match on name or phone (case-insensitive)."""
    # Normalize query to lowercase for case-insensitive matching
    query = input("Enter member ID, name, or phone to search: ").strip().lower()
    if query == "":
        print("Search input cannot be empty.")
        return

    members = fh.read_records("members")
    matches = []

    # Collect matching records by exact ID, partial name, or partial phone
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

    # Display matching results in the same formatted table layout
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
    """Update a member's phone number, email address, or subscription plan."""
    # Step 1: Get and validate member ID input
    member_id = input("Enter member ID to update: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    # Step 2: Load all records and search for the target member
    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return

    # Step 3: Show update options
    print(f"Updating {target['name']} ({target['member_id']}) - Current plan: {target['plan']}")
    print("1. Phone")
    print("2. Email")
    print("3. Plan")
    field_choice = input("Choose field to update: ").strip()

    # Option 1: Validate and update phone number
    if field_choice == "1":
        while True:
            phone = input("Enter new phone number: ").strip()
            phone_ok = all(ch.isdigit() or ch in "+- " for ch in phone)
            digit_count = sum(1 for ch in phone if ch.isdigit())
            if phone_ok and 7 <= digit_count <= 15:
                target["phone"] = phone
                break
            print("Invalid phone number. Enter between 7 and 15 digits.")

    # Option 2: Validate and update email address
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
            target["email"] = email
            break

    # Option 3: Validate new plan and extend expiry date from max(today, old expiry)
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
                # Preserve remaining days if active; start from today if expired
                base_date = max(today_date, old_expiry)
                new_expiry = base_date + timedelta(days=PLANS[plan])
                target["expiry_date"] = new_expiry.strftime("%Y-%m-%d")
                break
            print("Invalid plan. Try again.")

    else:
        print("Invalid choice.")
        return

    # Step 4: Save updated list back to members.txt
    fh.write_records("members", members)
    print("Member updated successfully.")


def renew_membership():
    """Extend a member's expiry_date by plan days from max(today, old expiry) and set status to active."""
    # Step 1: Get and validate member ID
    member_id = input("Enter member ID to renew: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    # Step 2: Load records and locate target member
    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return

    # Step 3: Show current details and let officer choose plan (or keep existing)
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

    # Step 4: Calculate new expiry date from the later of today or old expiry
    old_expiry = datetime.strptime(target["expiry_date"], "%Y-%m-%d").date()
    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    base_date = max(today_date, old_expiry)
    new_expiry = base_date + timedelta(days=PLANS[plan])

    # Step 5: Update plan, expiry date, and reactivate status
    target["plan"] = plan
    target["expiry_date"] = new_expiry.strftime("%Y-%m-%d")
    target["status"] = "active"

    # Step 6: Save updated records to members.txt
    fh.write_records("members", members)
    print(f"Membership renewed. New expiry date: {target['expiry_date']}")


# ---------- DELETE ----------
def deactivate_member():
    """Mark a member as inactive unless they are already inactive or have active bookings."""
    # Step 1: Get and validate member ID
    member_id = input("Enter member ID to deactivate: ").strip().lower()
    if member_id == "":
        print("Member ID cannot be empty.")
        return

    # Step 2: Load records and find target member
    members = fh.read_records("members")
    target = None
    for m in members:
        if m["member_id"].lower() == member_id:
            target = m
            break

    if target is None:
        print("Member not found.")
        return

    # Step 3: Prevent redundant deactivation if already inactive
    if target["status"] == "inactive":
        print(f"Member {target['member_id']} is already inactive.")
        return

    # Step 4: Cross-module business rule - block deactivation if active bookings exist
    if booking.has_active_bookings(member_id=target["member_id"]):
        print("Cannot deactivate member: active bookings exist.")
        return

    # Step 5: Soft-delete by changing status to inactive and saving to file
    target["status"] = "inactive"
    fh.write_records("members", members)
    print(f"Member {target['member_id']} set to inactive.")


# ---------- REPORT ----------
def membership_report():
    """Display active members, members expiring within 7 days, and expired/inactive members."""
    members = fh.read_records("members")
    if len(members) == 0:
        print("No members registered yet.")
        return

    # Define date window: today through 7 days from now
    today_date = datetime.strptime(v.today(), "%Y-%m-%d").date()
    cutoff_date = today_date + timedelta(days=7)

    # Lists to categorize members
    active_members = []
    expired_members = []
    expiring_soon = []

    # Step 1: Sort each member into the appropriate category
    for m in members:
        expiry_date = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date()
        is_active = m["status"] == "active" and expiry_date >= today_date

        if is_active:
            active_members.append(m)
            # Flag active members whose expiry falls within the next 7 days
            if today_date <= expiry_date <= cutoff_date:
                expiring_soon.append(m)
        elif expiry_date < today_date or m["status"] != "active":
            expired_members.append(m)

    # Step 2: Print Active Members section
    print(f"\n=== Active Members ({len(active_members)}) ===")
    if len(active_members) == 0:
        print("None")
    else:
        for m in active_members:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")

    # Step 3: Print Expiring Soon section (next 7 days)
    print(f"\n=== Expiring in Next 7 Days ({len(expiring_soon)}) ===")
    if len(expiring_soon) == 0:
        print("None")
    else:
        for m in expiring_soon:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")

    # Step 4: Print Expired / Inactive Members section
    print(f"\n=== Expired Members ({len(expired_members)}) ===")
    if len(expired_members) == 0:
        print("None")
    else:
        for m in expired_members:
            print(f"- {m['member_id']} | {m['name']} | Plan: {m['plan']} | Expiry: {m['expiry_date']}")


def menu(user):
    """Display the Membership Officer menu and dispatch selected actions."""
    # Map menu choices to (label, function) pairs
    actions = {
        "1": ("Register new member", register_member),
        "2": ("View members", view_members),
        "3": ("Search member", search_member),
        "4": ("Update member info", update_member),
        "5": ("Renew membership", renew_membership),
        "6": ("Deactivate / delete member", deactivate_member),
        "7": ("Active & expiring membership report", membership_report),
    }

    # Loop until officer selects 0 to logout
    while True:
        print("\n--- Membership Officer ---")
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")
        print("0. Logout")

        choice = input("Choose: ").strip()
        if choice == "0":
            return
        if choice in actions:
            # Call the chosen function and pause before returning to menu
            actions[choice][1]()
            v.pause()
        else:
            print("Invalid choice.")

            print("Invalid choice.")
