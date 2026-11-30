"""
Booking Officer module
Owner: Vepa Garayev (TP194657)
Files: bookings.txt (main); reads facilities.txt, members.txt.
"""
from common import file_handler as fh
from common import validation as v


from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
USER_FILE = BASE_DIR / "data" / "users.txt"
BOOKINGS_FILE = BASE_DIR / "data" / "bookings.txt"

facilities = [
    '1. Badminton Court',
    '2. Basketball Court',
    '3. Fitness rooms',
    '4. Exercise classes',
]

booking_times = [
    '1. 9am-10am',
    '2. 10am-11am',
    '3. 11am-12pm',
    '4. 12pm-1pm',
    '5. 1pm-2pm',
    '6. 2pm-3pm',
    '7. 3pm-4pm',
    '8. 4pm-5pm',
    '9. 5pm-6pm',
    '10. 6pm-7pm',
    '11. 7pm-8pm',
    '12. 8pm-9pm',
]


def _get_lines():
    if not BOOKINGS_FILE.exists():
        return []
    with open(BOOKINGS_FILE, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def create_booking(user):
    username = user['username']
    user_id = user.get('user_id') or user.get('id') or ''

    print(facilities)
    facility_choice = int(input('Enter your facility choice (1-4): '))
    if facility_choice < 1 or facility_choice > 4:
        print('Invalid facility choice. Please try again.')
        return

    print(booking_times)
    booking_time_choice = int(input('Enter your booking time choice (1-12): '))
    if booking_time_choice < 1 or booking_time_choice > 12:
        print('Invalid booking time choice. Please try again.')
        return

    lines = _get_lines()
    for i in lines:
        parts = i.split('|')
        if len(parts) >= 5 and parts[3] == str(facility_choice) and parts[4] == str(booking_time_choice):
            print('This facility is already booked for the selected time. Please try again.')
            return

    fc2=facilities[facility_choice-1].split('. ')[1]
    tc2=booking_times[booking_time_choice-1].split('. ')[1]
    book_time = datetime.now().strftime('%d-%m-%Y %H:%M:%S')
    booking_cycle = len(lines)
    BOOKINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(BOOKINGS_FILE, 'a', encoding='utf-8') as file:
        booking_cycle += 1
        file.write(f'B{booking_cycle}|{user_id}|{username}|{fc2}|{tc2}|{book_time}\n')
        print(f'Booking created successfully for {username} at {book_time}.')

def read_bookings():
    lines = _get_lines()
    if not lines:
        print('No bookings found.')
    else:
        print('Bookings:')
        for line in lines:
            booking_details = line
            print(booking_details)

def update_booking(user):
    lines = _get_lines()
    if not lines:
        print('No bookings found.')
    else:
        print('Bookings:')
        for line in lines:
            booking_details = line
            print(booking_details)
        update_choice=int(input('Which line do you want to update?'))
        for i in range(1, len(lines)+1):
            if update_choice==i:
                print('You have selected line', i)
                print('Booking details:', lines[i-1])

        print(facilities)    
        new_facility_choice = int(input('Enter your new facility choice (1-4): '))
        nfc2=facilities[new_facility_choice-1].split('. ')[1]
        if new_facility_choice < 1 or new_facility_choice > 4:
            print('Invalid facility choice. Please try again.')
            return

        print(booking_times)    
        new_time_choice = int(input('Enter your new booking time choice (1-12): '))
        ntc2=booking_times[new_time_choice-1].split('. ')[1]
        if new_time_choice < 1 or new_time_choice > 12:
            print('Invalid booking time choice. Please try again.')
            return

        idx=update_choice-1
        parts=lines[idx].split('|')
        booking_id=parts[0]        
        username = user['username']
        user_id = user.get('user_id') or user.get('id') or ''
        book_time = datetime.now().strftime('%d-%m-%Y %H:%M:%S')
        with open(BOOKINGS_FILE, 'w', encoding='utf-8') as file:
            print('Booking updated successfully.')
            for k in range(len(lines)):
                if k!= idx:
                    file.write(lines[k] + '\n')
            file.write(f'{booking_id}|{user_id}|{username}|{nfc2}|{ntc2}|{book_time}\n')

def delete_booking():
    lines = _get_lines()
    if not lines:
        print('No bookings found.')
    else:
        print('Bookings:')
        for line in lines:
            booking_details = line
            print(booking_details)
        delete_choice=int(input('Which line do you want to delete?'))
        for i in range(1, len(lines)+1):
            if delete_choice==i:
                print('You have selected line', i)
                print('Booking details:', lines[i-1])
                confirm=input('Are you sure you want to delete this booking? (y/n): ')
                if confirm.lower()=='y':
                    with open(BOOKINGS_FILE, 'w', encoding='utf-8') as file:
                        for j in range(len(lines)):
                            if j!= delete_choice-1:
                                file.write(lines[j] + '\n')
                    print('Booking deleted successfully.')
                else:
                    print('Booking deletion cancelled.')


def menu(user):
    while True:
        print('\nWelcome to the Booking Page!')
        print(' 1. Create a booking \n 2. Read \n 3. Update \n 4. Delete \n 0. Back')
        user_process_input = int(input('Which process do you want to do? '))

        if user_process_input == 1:
            create_booking(user)
        elif user_process_input == 2:
            read_bookings()
        elif user_process_input == 3:
            update_booking(user)
        elif user_process_input == 4:
            delete_booking()
        elif user_process_input == 0:
            break
        else:
            print('Invalid selection.')
