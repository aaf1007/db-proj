import sqlite3

def run_integrity_checks(cur):
    print("=" * 70)
    print(" DATA INTEGRITY & LOGIC CHECKS")
    print("=" * 70)

    # 1. Foreign Key Integrity Check (Built-in SQLite check)
    fk_violations = cur.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_violations:
        print("❌ Foreign Key Check: FAILED")
        for v in fk_violations:
            print(f"   - Table '{v[0]}', RowID {v[1]} references missing key in '{v[2]}'")
    else:
        print("✅ Foreign Key Check: PASSED (No orphaned references)")

    # 2. Check: All Personnel exist in Members
    cur.execute("""
        SELECT p.name, p.email 
        FROM Personnel p
        LEFT JOIN Members m ON p.name = m.name AND p.email = m.email
        WHERE m.name IS NULL
    """)
    orphaned_staff = cur.fetchall()
    if orphaned_staff:
        print(f"❌ Personnel Check: FAILED ({len(orphaned_staff)} staff members not in Members)")
        for s in orphaned_staff:
            print(f"   - Orphaned Staff: {s['name']} <{s['email']}>")
    else:
        print("✅ Personnel Check: PASSED (100% of staff exist in Members)")

    # 3. Check: Fines exist ONLY for returned items where returnDate > dueDate
    cur.execute("""
        SELECT f.fineId, f.loanId, l.dueDate, l.returnDate
        FROM Fines f
        JOIN Loan l ON f.loanId = l.loanId
        WHERE l.returnDate IS NULL OR l.returnDate <= l.dueDate
    """)
    invalid_fines = cur.fetchall()
    if invalid_fines:
        print(f"❌ Fines Eligibility Check: FAILED ({len(invalid_fines)} invalid fine records)")
        for f in invalid_fines:
            print(f"   - Fine ID {f['fineId']} on Loan ID {f['loanId']} is not late/returned")
    else:
        print("✅ Fines Eligibility Check: PASSED (Fines exist strictly for late returned loans)")

    # 4. Check: Catalogue status matches active loans
    cur.execute("""
        SELECT c.itemId, c.status
        FROM LibraryCatalogue c
        WHERE (c.status = 'Unavailable' AND c.itemId NOT IN (SELECT itemId FROM Loan WHERE returnDate IS NULL))
           OR (c.status = 'Available' AND c.itemId IN (SELECT itemId FROM Loan WHERE returnDate IS NULL))
    """)
    status_mismatches = cur.fetchall()
    if status_mismatches:
        print(f"❌ Catalogue Status Sync: FAILED ({len(status_mismatches)} mismatches found)")
    else:
        print("✅ Catalogue Status Sync: PASSED (Availability strictly reflects active loans)")

    print("\n")


def print_all_table_entries(db_path="library.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Enables column-name access
    cur = conn.cursor()

    tables = [
        "Members",
        "Personnel",
        "SocialRooms",
        "LibraryCatalogue",
        "FutureAcquisitions",
        "Loan",
        "Fines",
        "HelpRequest",
        "Events",
        "Register"
    ]

    # Print Table Entries
    for table in tables:
        print("=" * 70)
        print(f" TABLE: {table}")
        print("=" * 70)

        try:
            cur.execute(f"SELECT * FROM {table}")
            rows = cur.fetchall()

            if not rows:
                print("  (No rows found)\n")
                continue

            headers = rows[0].keys()
            print(" | ".join(headers))
            print("-" * 70)

            for row in rows:
                print(" | ".join(str(row[col]) for col in headers))

            print(f"\nTotal Count: {len(rows)} row(s)\n")

        except sqlite3.Error as e:
            print(f"Error querying table {table}: {e}\n")

    # Run Database Integrity & Logic Checks at the end
    run_integrity_checks(cur)

    conn.close()

if __name__ == "__main__":
    print_all_table_entries("library.db")