-- COSC 2355 Project Phase 5
-- Team members: David Abakasanga, Thandie Williams, Jorge Andres Ballen Graffe
-- Project: Campus Club and Event Management System

-- Part 1: Drop tables 
DROP TABLE IF EXISTS Registration;
DROP TABLE IF EXISTS Membership;
DROP TABLE IF EXISTS Event;
DROP TABLE IF EXISTS Location;
DROP TABLE IF EXISTS Club;
DROP TABLE IF EXISTS Student;

-- Part 2: Create tables and constraints
CREATE TABLE Student (
    StudentID INTEGER PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Email VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE Club (
    ClubID VARCHAR(10) PRIMARY KEY,
    ClubName VARCHAR(100) NOT NULL UNIQUE,
    Description TEXT,
    FoundedDate DATE NOT NULL
);

CREATE TABLE Location (
    LocationID VARCHAR(10) PRIMARY KEY,
    BuildingName VARCHAR(100) NOT NULL,
    RoomNumber VARCHAR(20) NOT NULL,
    Capacity INTEGER NOT NULL CHECK (Capacity > 0),
    UNIQUE (BuildingName, RoomNumber)
);

CREATE TABLE Event (
    EventID VARCHAR(10) PRIMARY KEY,
    EventName VARCHAR(150) NOT NULL,
    EventDate DATE NOT NULL,
    EventTime TIME NOT NULL,
    ClubID VARCHAR(10) NOT NULL REFERENCES Club(ClubID),
    LocationID VARCHAR(10) NOT NULL REFERENCES Location(LocationID)
);

CREATE TABLE Membership (
    MembershipID INTEGER PRIMARY KEY,
    StudentID INTEGER NOT NULL REFERENCES Student(StudentID),
    ClubID VARCHAR(10) NOT NULL REFERENCES Club(ClubID),
    JoinDate DATE NOT NULL,
    MemberRole VARCHAR(20) NOT NULL DEFAULT 'Member'
        CHECK (MemberRole IN ('Member', 'Officer')),
    MembershipStatus VARCHAR(20) NOT NULL DEFAULT 'Active'
        CHECK (MembershipStatus IN ('Active', 'Inactive')),
    UNIQUE (StudentID, ClubID)
);

CREATE TABLE Registration (
    RegistrationID INTEGER PRIMARY KEY,
    StudentID INTEGER NOT NULL REFERENCES Student(StudentID),
    EventID VARCHAR(10) NOT NULL REFERENCES Event(EventID),
    RegistrationDate DATE NOT NULL,
    AttendanceStatus VARCHAR(20) NOT NULL DEFAULT 'Registered'
        CHECK (AttendanceStatus IN ('Registered', 'Attended', 'Canceled')),
    UNIQUE (StudentID, EventID)
);

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;


-- Part 3: Insert sample data

-- students
INSERT INTO Student (StudentID, Name, Email) VALUES
(1, 'John Smith', 'john@hcu.edu'),
(2, 'Maria Garcia', 'maria@hcu.edu'),
(3, 'David Brown', 'david@hcu.edu'),
(4, 'Sarah Johnson', 'sarah@hcu.edu'),
(5, 'Michael Lee', 'michael@hcu.edu');

-- clubs
INSERT INTO Club (ClubID, ClubName, Description, FoundedDate) VALUES
('C001', 'Computer Science Club', 'Programming and technology', '2022-08-15'),
('C002', 'Sports Club', 'Sports and fitness activities', '2021-09-10'),
('C003', 'Art Club', 'Art and creative activities', '2023-01-20');

-- locations
INSERT INTO Location (LocationID, BuildingName, RoomNumber, Capacity) VALUES
('L001', 'Science Building', '101', 50),
('L002', 'Student Center', '202', 100),
('L003', 'Arts Building', '105', 30);

-- events
INSERT INTO Event (EventID, EventName, EventDate, EventTime, ClubID, LocationID) VALUES
('E001', 'Coding Workshop', '2026-12-01', '14:00', 'C001', 'L001'),
('E002', 'Basketball Tournament', '2026-12-05', '16:00', 'C002', 'L002'),
('E003', 'Art Exhibition', '2026-12-10', '11:00', 'C003', 'L003');

-- memberships
INSERT INTO Membership (MembershipID, StudentID, ClubID, JoinDate, MemberRole, MembershipStatus) VALUES
(1, 1, 'C001', '2026-08-20', 'Member', 'Active'),
(2, 2, 'C001', '2026-08-21', 'Officer', 'Active'),
(3, 3, 'C002', '2026-08-22', 'Member', 'Active'),
(4, 4, 'C003', '2026-08-23', 'Member', 'Active'),
(5, 5, 'C002', '2026-08-24', 'Member', 'Inactive');

-- registrations
INSERT INTO Registration (RegistrationID, StudentID, EventID, RegistrationDate, AttendanceStatus) VALUES
(1, 1, 'E001', '2026-11-10', 'Registered'),
(2, 2, 'E001', '2026-11-11', 'Registered'),
(3, 3, 'E002', '2026-11-12', 'Registered'),
(4, 4, 'E003', '2026-11-12', 'Registered'),
(5, 5, 'E002', '2026-11-13', 'Registered');


-- Part 4: Verify tables

SELECT * FROM Student;
SELECT * FROM Club;
SELECT * FROM Location;
SELECT * FROM Event;
SELECT * FROM Membership;
SELECT * FROM Registration;


-- Part 5: Five useful queries

-- Query 1: Find all active club memberships.
SELECT *
FROM Membership
WHERE MembershipStatus = 'Active';

-- Query 2: List all events sorted by date.
SELECT *
FROM Event
ORDER BY EventDate ASC;

-- Query 3: Show students and the clubs they joined.
SELECT Student.Name, Club.ClubName
FROM Membership
JOIN Student ON Membership.StudentID = Student.StudentID
JOIN Club ON Membership.ClubID = Club.ClubID;

-- Query 4: Show each event and its location.
SELECT Event.EventName, Location.BuildingName,
       Location.RoomNumber
FROM Event
JOIN Location ON Event.LocationID = Location.LocationID;

-- Query 5: Count the number of members in each club.
SELECT Club.ClubName, COUNT(Membership.StudentID) AS TotalMembers
FROM Club
LEFT JOIN Membership ON Club.ClubID = Membership.ClubID
GROUP BY Club.ClubName
ORDER BY TotalMembers DESC;

-- Team Contributions
-- Group 7
-- David Abakasanga: Worked on the database structure,
-- table creation, and primary and foreign keys.

-- Thandie Williams: Worked on inserting sample data,
-- checking table relationships, and verifying records.

-- Jorge Andres Ballen Graffe: Worked on SQL queries,
-- testing the database in DBeaver, and organizing
-- the final SQL script.

-- AI Attribution
-- AI Tool Used: OpenAI
-- AI was used for troubleshooting errors.

