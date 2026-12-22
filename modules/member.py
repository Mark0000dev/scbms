"""
Member (Self-Service) Module
Owner: Liyaqat Rafiq Lone (TP194752)

This module allows members to manage their own
bookings, fitness classes and contact information.
"""

# Import the file handling module for reading and writing files
from common import file_handler as fh

# Import validation functions using the alias v
from common import validation as v

# Import existing booking and fitness modules
# to reuse functions and avoid code duplication
from modules import booking, fitness


# CREATE: Allow a member to book a sports facility
def make_booking(member_id):

    # Display facilities and ask for a date and time slot
    # Use booking.create_booking() to create the booking
    print("TODO: make_booking")


# CREATE: Allow a member to register for a fitness class
def register_class(member_id):

    # Display available fitness classes
    # Register the member using the fitness module
    print("TODO: register_class")


# READ: Display available facilities and fitness classes
def view_facilities_and_classes(member_id):

    # Show active facilities and remaining class places
    print("TODO: view_facilities_and_classes")


# UPDATE: Allow members to modify their own bookings
def update_my_booking(member_id):

    # Display only the member's upcoming bookings
    # Check whether the new time slot is available
    print("TODO: update_my_booking")


# UPDATE: Allow members to change their contact details
def update_contact(member_id):

    # Update the member's phone number or email
    # Save the updated information in members.txt
    print("TODO: update_contact")


# DELETE: Allow members to cancel their own bookings
def cancel_my_booking(member_id):

    # Check booking ownership and booking date
    # Use booking.cancel_booking() to cancel
    print("TODO: cancel_my_booking")


# DELETE: Allow members to cancel a class registration
def cancel_my_registration(member_id):

    # Display the member's registrations
    # Use fitness.remove_registration() to cancel
    print("TODO: cancel_my_registration")


# REPORT: Display personal booking and class history
def my_history(member_id):

    # Display booking history and class attendance
    print("TODO: my_history")


# Main menu for the logged-in member
def menu(user):

    # Retrieve the logged-in member's unique ID
    member_id = user["linked_id"]

    # Dictionary containing menu labels and function references
    actions = {
        "1": ("Book a facility", make_booking),
        "2": ("Register for a fitness class", register_class),
        "3": ("View facilities & classes", view_facilities_and_classes),
        "4": ("Update my booking", update_my_booking),
        "5": ("Update my contact details", update_contact),
        "6": ("Cancel my booking", cancel_my_booking),
        "7": ("Cancel class registration", cancel_my_registration),
        "8": ("My booking & class history", my_history),
    }

    # Repeat the menu until the member logs out
    while True:

        # Display the current member's ID
        print(f"\n--- Member Area ({member_id}) ---")

        # Loop through the dictionary to display menu options
        for key, (label, _) in actions.items():
            print(f"{key}. {label}")

        # Display logout option
        print("0. Logout")

        # Accept user input and remove extra spaces
        choice = input("Choose: ").strip()

        # Exit the member menu if the user selects zero
        if choice == "0":
            return

        # Check whether the selected option exists
        if choice in actions:

            # Retrieve and execute the selected function
            # Pass the logged-in member's ID
            actions[choice][1](member_id)

            # Pause to allow the member to read the output
            v.pause()

        else:
            # Display an error for an invalid selection
            print("Invalid choice.")
