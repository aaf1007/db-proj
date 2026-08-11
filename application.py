import sqlite3 as sql
from datetime import datetime, timedelta

def main():
    conn = sql.connect('library.db')
    conn.execute("PRAGMA foreign_keys = ON;")  # Enforcing foreign key constraints
    conn.row_factory = sql.Row
    cursor = conn.cursor()

    print("Welcome to the Library!")
    print("---------------------------")

    try:
        name = input("Enter your full name: ").strip().title()
        email = input("Enter your email address: ").strip().lower()

        if not name or not email:
            print("\nName and Email need to be valid and cannot be empty!\n")
            conn.close()
            return

        check_query = """
            SELECT name, email, joinDate FROM Members 
            WHERE name = ? COLLATE NOCASE 
            AND email = ? COLLATE NOCASE
        """
        cursor.execute(check_query, (name, email))
        member = cursor.fetchone()

        if not member:
            print(f"No account found with name: '{name}' and email: {email}.")
            print("Please visit the library front desk to set up your library membership.\n")
            conn.close()
            return

        print(f"Welcome {member['name']}!\n")

    except KeyboardInterrupt:
        print("\n\nSession cancelled by user. Exiting...\n")
        conn.close()
        return
    except sql.Error as e:
        print(f"\nDatabase error occurred during login: {e}\n")
        conn.close()
        return

    while True:
        # Showing Options
        print("Choose from an option below:")
        print("1. Find an item in the Library")
        print("2. Request an item that the Library should obtain")
        print("3. Borrow an item from the Library")
        print("4. Return a borrowed item from the Library")
        print("5. Donate an item to the Library")
        print("6. Find social events in the Library")
        print("7. Register for a social event")
        print("8. Sign-Up to volunteer at the Library")
        print("9. Submit a help request to the Librarian/Personnel of the Library")
        print("10. Exit")

        try:
            while True:
                try:
                    user_option = int(input("Choose an option number from the list above: "))
                    if user_option >= 1 and user_option <= 10:
                        break
                    print("Please provide a valid option number from 1 to 10 from the list above: ")
                except ValueError:
                    print("Please provide a valid option number from 1 to 10 from the list above: ")

            if user_option == 1:
                print("\n--- Find an Item from the Library Catalogue---\n")
                try:            
                    print("1. Find an item by item ID")
                    print("2. Find an item by title")
                    print("3. Find by item type")

                    sub_choice = input("\nChoose an option from above (1, 2, 3): ").strip()
                    if sub_choice == '1':
                        try:
                            item_id = int(input("\nEnter the item ID: "))
                            query = "SELECT * FROM LibraryCatalogue WHERE itemId = ?"
                            cursor.execute(query, (item_id,))
                            item = cursor.fetchone()
    
                            if item:
                                print("\n--- Item Found ---")
                                print(f"ID:        {item['itemId']}")
                                print(f"Title:     {item['title']}")
                                print(f"Type:      {item['itemType']}")
                                print(f"Status:    {item['status']}")
                                donor = item['donorName'] if item['donorName'] else "N/A"
                                print(f"Donor:     {donor}\n")
                            else:
                                print(f"\nNo item found with item ID {item_id}.\n")
                        except ValueError:
                            print("\nInvalid Item ID!\n")
                    elif sub_choice == '2':
                        search_title = input("\nEnter the title (or partial title) of the item you are looking for: ").strip()

                        if not search_title:
                            print("\nSearch query cannot be empty! Cancelling Operation...\n")
                            continue

                        query = "SELECT * FROM LibraryCatalogue WHERE title LIKE ? COLLATE NOCASE"
                        cursor.execute(query, (f"%{search_title}%",))
                        results = cursor.fetchall()

                        if results:
                            print(f"\n--- Found {len(results)} matching item(s) ---\n")
                            for item in results:
                                print(f"~ ID {item['itemId']}: '{item['title']}' ({item['itemType']}) - Status: {item['status']}")
                            print()
                        else:
                            print(f"\nNo items found matching '{search_title}'.\n")
                    elif sub_choice == '3':
                        search_type = input("\nEnter the item type (e.g. BOOK, DVD, AUDIOBOOK, EBOOK, MAGAZINE, JOURNAL, RECORD): ").strip().upper()

                        if not search_type:
                            print("\nSearch query cannot be empty! Cancelling Operation...\n")
                            continue

                        query = "SELECT * FROM LibraryCatalogue WHERE itemType = ?"
                        cursor.execute(query, (search_type,))
                        results = cursor.fetchall()

                        if results:
                            print(f"\n--- Found {len(results)} item(s) of type '{search_type}' ---\n")
                            for item in results:
                                print(f"~ ID {item['itemId']}: '{item['title']}' ({item['itemType']}) - Status: {item['status']}")
                            print()
                        else:
                            print(f"\nNo items found matching type '{search_type}'.\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main page...\n")
                    continue
                except sql.Error as e:
                    print(f"\nDatabase error occurred: {e} Try again later.\n")

            elif user_option == 2:
                print("\n--- Request an Item for the Library ---")
                try:
                    title = input("\nEnter the title of the item you want to request: ").strip().title()
                    if not title:
                        print("\nTitle cannot be empty! Cancelling Operation...\n")
                        continue

                    allowed_types = {"BOOK", "DVD", "AUDIOBOOK", "EBOOK", "MAGAZINE", "JOURNAL", "RECORD"}
                    item_type = input("Enter the item type (e.g. BOOK, DVD, AUDIOBOOK, EBOOK, MAGAZINE, JOURNAL, RECORD): ").strip().upper()
                    if item_type not in allowed_types:
                        print(f"\nWe do not accept '{item_type}' items and only accept those from the options provided above. Cancelling operation...\n")
                        continue

                    sql_query = """
                        INSERT INTO FutureAcquisitions (title, itemType, status, requesterName, requesterEmail)
                        VALUES (?, ?, 'Requested', ?, ?)
                    """
                    cursor.execute(sql_query, (title, item_type, member['name'], member['email']))
                    conn.commit()

                    print(f"\nSuccess! Your request for '{title}' ({item_type}) has been submitted.")
                    print("The library personnel will review your acquisition request soon!\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main menu...\n")
                    continue
                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Try again later.\n")
            
            elif user_option == 3:
                print("\n--- Borrow an Item ---\n")
                try:
                    try:
                        item_id = int(input("Enter the Item ID to borrow: "))
                    except ValueError:
                        print("Item ID must be a valid number! Cancelling Operation...\n")
                        continue

                    cursor.execute("SELECT itemId, title, status FROM LibraryCatalogue WHERE itemId = ?", (item_id,))
                    item = cursor.fetchone()

                    if not item:
                        print(f"\nItem ID {item_id} does not exist in the library catalogue. Cancelling Operation...\n")
                        continue

                    if item['status'] != 'Available':
                        print(f"\nSorry, '{item['title']}' is currently Unavailable and cannot be borrowed.\n")
                        continue

                    loan_date = datetime.now()
                    due_date = loan_date + timedelta(days=21)

                    loan_date_str = loan_date.strftime("%Y-%m-%d")
                    due_date_str = due_date.strftime("%Y-%m-%d")

                    cursor.execute("""
                        INSERT INTO Loan (borrowDate, dueDate, returnDate, itemId, memberName, memberEmail)
                        VALUES (?, ?, NULL, ?, ?, ?)
                    """, (loan_date_str, due_date_str, item_id, member['name'], member['email']))

                    cursor.execute("""
                        UPDATE LibraryCatalogue 
                        SET status = 'Unavailable' 
                        WHERE itemId = ?
                    """, (item_id,))

                    conn.commit()

                    print(f"\nSuccess! You have borrowed '{item['title']}'.")
                    print(f"Due Date: {due_date_str} (Please return on time to avoid fines!)\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main page...\n")
                    continue
                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Try again later.\n")

            elif user_option == 4:
                print("\n--- Return an Item ---\n")
                try:
                    try:
                        item_id = int(input("Enter the Item ID of item you are returning: "))
                    except ValueError:
                        print("Item ID must be a valid number! Cancelling Operation...\n")
                        continue

                    cursor.execute("""
                        SELECT loanId, dueDate FROM Loan 
                        WHERE itemId = ? 
                        AND memberName = ? COLLATE NOCASE 
                        AND memberEmail = ? COLLATE NOCASE 
                        AND returnDate IS NULL
                    """, (item_id, member['name'], member['email']))
                    loan = cursor.fetchone()

                    if not loan:
                        print(f"\nNo active loan found for Item ID {item_id} under your account.\n")
                        continue

                    today = datetime.now().date()
                    today_str = today.strftime("%Y-%m-%d")
                    due_date = datetime.strptime(loan['dueDate'], "%Y-%m-%d").date()

                    cursor.execute("""
                        UPDATE Loan 
                        SET returnDate = ? 
                        WHERE loanId = ?
                    """, (today_str, loan['loanId']))

                    cursor.execute("""
                        UPDATE LibraryCatalogue 
                        SET status = 'Available' 
                        WHERE itemId = ?
                    """, (item_id,))

                    if today > due_date:
                        days_overdue = (today - due_date).days
                        fine_rate_per_day = 1  # $1 fine per day
                        fine_amount = round(days_overdue * fine_rate_per_day, 2)

                        cursor.execute("""
                            INSERT INTO Fines (amount, loanId, isPaid, memberName, memberEmail)
                            VALUES (?, ?, 0, ?, ?)
                        """, (fine_amount, loan['loanId'], member['name'], member['email']))

                        conn.commit()
                        print(f"\nItem returned successfully, but it was {days_overdue} day(s) overdue!")
                        print(f"A fine of ${fine_amount:.2f} has been added to your account.\n")
                    else:
                        conn.commit()
                        print(f"\nItem returned on time! Thank you!\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main page...\n")
                    continue
                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Try again later.\n")

            elif user_option == 5:
                print("\n--- Donate an Item ---\n")
                try:
                    title = input("\nEnter the title of the item you are donating: ").strip().title()
                    if not title:
                        print("\nTitle cannot be empty! Cancelling Operation...\n")
                        continue

                    allowed_types = {"BOOK", "DVD", "AUDIOBOOK", "EBOOK", "MAGAZINE", "JOURNAL", "RECORD"}
                    item_type = input("Enter the item type (e.g. BOOK, DVD, AUDIOBOOK, EBOOK, MAGAZINE, JOURNAL, RECORD): ").strip().upper()
                    if item_type not in allowed_types:
                        print(f"\nWe do not accept '{item_type}' items and only accept those from the options provided above. Cancelling operation...\n")
                        continue

                    sql_query = """
                        INSERT INTO LibraryCatalogue (title, itemType, status, donorName, donorEmail)
                        VALUES (?, ?, 'Available', ?, ?)
                    """
                    cursor.execute(sql_query, (title, item_type, member['name'], member['email']))
                    conn.commit()

                    print(f"\nThanks for donating '{title}' ({item_type})! It will now be added to our Library Catalogue!\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main page...\n")
                    continue
                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Try again later.\n")

            elif user_option == 6:
                print("\n--- Find Social Events ---")
                try:
                    print("1. View all events")
                    print("2. Filter events by audience type")
                    
                    sub_choice = input("Choose an option from above (1 or 2): ").strip()
                    
                    events = []
                    
                    if sub_choice == "1":
                        cursor.execute("""
                            SELECT eventId, name, targetAudience, eventDate, startTime, endTime, roomId 
                            FROM Events 
                            ORDER BY eventDate ASC, startTime ASC
                        """)
                        events = cursor.fetchall()
                        
                    elif sub_choice == "2":
                        print("\nAvailable Audience Types:")
                        print(" - Children")
                        print(" - Teens")
                        print(" - Adults")
                        print(" - Seniors")
                        print(" - Families")
                        print(" - All Ages")
                        
                        target_audience = input("\nEnter your preferred audience type: ").strip().title()
                        
                        if not target_audience:
                            print("\nAudience type cannot be empty! Cancelling Operation...\n")
                            continue

                        cursor.execute("""
                            SELECT eventId, name, targetAudience, eventDate, startTime, endTime, roomId 
                            FROM Events 
                            WHERE targetAudience = ? COLLATE NOCASE
                            ORDER BY eventDate ASC, startTime ASC
                        """, (target_audience,))
                        events = cursor.fetchall()
                        
                    else:
                        print("\nInvalid option! Cancelling Operation...\n")
                        continue

                    if events:
                        print(f"\n~~~~~~~~~~~~~~~~~~~~~~~~ EVENTS FOUND ({len(events)}) ~~~~~~~~~~~~~~~~~~~~~~~~")
                        for event in events:
                            print(f"Event ID:    {event['eventId']}")
                            print(f"Name:        {event['name']}")
                            print(f"Date:        {event['eventDate']}")
                            print(f"Start Time:  {event['startTime']}")
                            print(f"End Time:    {event['endTime']}")
                            print(f"Audience:    {event['targetAudience']}")
                            print(f"Room #:      {event['roomId']}")
                            print("-" * 65)
                        print()
                    else:
                        print("\nNo matching social events found in the schedule.\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main menu...\n")
                    continue

                except sql.Error as e:
                    print(f"\nDatabase error occurred: {e} Please try again later.\n")

            elif user_option == 7:
                print("\n--- Social Event Registration ---")
                try:
                    try:
                        event_id = int(input("Enter the Event ID of the event you would like to register for: "))
                    except ValueError:
                        print("No event with such Event ID exists! Cancelling Operation...\n")
                        continue

                    cursor.execute("""
                        SELECT e.eventId, e.name, e.eventDate, e.endTime, r.capacity 
                        FROM Events e
                        JOIN SocialRooms r ON e.roomId = r.roomId
                        WHERE e.eventId = ?
                    """, (event_id,))
                    event = cursor.fetchone()

                    if not event:
                        print(f"Event ID {event_id} does not exist in the schedule.\n")
                        continue

                    event_end = f"{event['eventDate']} {event['endTime']}"
                    event_end_time = datetime.strptime(event_end, "%Y-%m-%d %H:%M")

                    # Cannot register if event has already happened
                    if datetime.now() > event_end_time:
                        print(f"\nRegistration Failed: This event has already ended.\n")
                        continue

                    cursor.execute("""
                        SELECT COUNT(*) AS total_registered 
                        FROM Register 
                        WHERE eventId = ?
                    """, (event_id,))
                    register_count = cursor.fetchone()['total_registered']

                    if register_count >= event['capacity']:
                        print(f"\nRegistration Failed: '{event['name']}' is Full!")
                        continue

                    cursor.execute("""
                        INSERT INTO Register (eventId, memberName, memberEmail)
                        VALUES (?, ?, ?)
                    """, (event_id, member['name'], member['email']))
                    
                    conn.commit()

                    print(f"\nSuccess! Registered {member['name']} for '{event['name']}' (Event #{event_id}).\n")

                except sql.IntegrityError:
                    conn.rollback()
                    print("\nYou are already registered for this event!\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main menu...\n")
                    continue

                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Please try again later.\n")

            elif user_option == 8:
                print("\n--- Library Volunteer Sign-Up ---")
                try:
                    cursor.execute("""
                        SELECT role FROM Personnel 
                        WHERE name = ? COLLATE NOCASE AND email = ? COLLATE NOCASE
                    """, (member['name'], member['email']))
                    existing_personnel = cursor.fetchone()

                    if existing_personnel:
                        print(f"\nYou are already registered as a Personnel with the role: '{existing_personnel['role']}'.\n")
                        continue

                    cursor.execute("""
                        INSERT INTO Personnel (name, email, joinDate, role)
                        VALUES (?, ?, ?, 'Volunteer')
                    """, (member['name'], member['email'], member['joinDate']))

                    conn.commit()
                    print(f"\nThank you, {member['name']}! You have been successfully registered as a Library Volunteer.")
                    print(f"The Library staff will soon contact you about future work hours and opportunities!\n")

                except sql.IntegrityError:
                    conn.rollback()
                    print("\nYou are already listed in the Personnel record!\n")

                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main menu...\n")
                    continue

                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Please try again later.\n")

            elif user_option == 9:
                print("\n--- Submit a Help Request ---\n")
                try:            
                    help_request = input("Please type your request/concern: ").strip()
                    if help_request:
                        sql_query = """
                            INSERT INTO HelpRequest (question, status, memberName, memberEmail)
                            VALUES (?, 'Open', ?, ?)
                        """
                        cursor.execute(sql_query, (help_request, member['name'], member['email']))
                        conn.commit()
                        print("\nA librarian or library personnel will process your request soon!\n")
                    else:
                        print("\nYou cannot submit an empty help request! Cancelling Operation...\n")
                        
                except KeyboardInterrupt:
                    print("\n\nOperation cancelled by user. Returning to main page...\n")
                    continue
                
                except sql.Error as e:
                    conn.rollback()
                    print(f"\nDatabase error occurred: {e} Try again later.\n")

            elif user_option == 10:
                print("\n--- Exiting ---\n")
                conn.close()
                break

        except KeyboardInterrupt:
            conn.close()
            break

if __name__ == "__main__":
    main()