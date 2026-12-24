Campus Club and Event Management System - Phase 6
COSC 2355, Team 7
Team members: David Abakasanga, Thandie Williams, Jorge Andres Ballen Graffe

REQUIREMENTS
- Python 3.9+ (Tkinter is included with the standard Python installer)
- PostgreSQL
- Python package: psycopg 3  ->  pip install "psycopg[binary]"

DATABASE SETUP
1. Create an empty database:   CREATE DATABASE clubdb;
2. Connect to it and run final_database.sql
   (psql -d clubdb -f final_database.sql, or open it in DBeaver and run as a script).
   This drops/recreates all 6 tables and inserts the sample data.

CONFIGURE THE CONNECTION
Open app.py and edit DB_CONFIG near the top, or set environment variables:
   DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
The password in app.py is a placeholder (YOUR_PASSWORD_HERE). Do not commit a real one.
For the final demo, set DB_HOST to the server's IP address or hostname.

RUN
   python app.py

WHAT THE APPLICATION DOES
- View Records:       lists memberships (Membership JOIN Student JOIN Club)
- Search:             by student name, student ID, or club name (parameterized, ILIKE)
- Add New:            inserts a membership (fill Student ID, Club, Role, Status; commits)
- Update Selected:    click a row, change Role/Status, press the button (commits)
- Delete Selected:    click a row, press the button, confirm (commits)
- Event Report:       JOIN of Event, Club, Location, and Registration with counts
- Club Member Counts: LEFT JOIN report of members per club
Constraint errors (duplicate membership, unknown student) show a message box.
All SQL uses %s placeholders; no user input is placed into SQL with string formatting.
