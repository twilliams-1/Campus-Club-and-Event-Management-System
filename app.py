"""
COSC 2355 Project Phase 6 - Campus Club and Event Management System
Team 7: David Abakasanga, Thandie Williams, Jorge Andres Ballen Graffe

Tkinter GUI connected to PostgreSQL using psycopg 3.
All user-supplied values use %s placeholders (parameterized queries).
"""
import os
import tkinter as tk
from tkinter import ttk, messagebox

import psycopg
from psycopg import errors

# ---------------------------------------------------------------------------
# Connection settings. Edit these or set environment variables.
# Use the server's IP/hostname instead of localhost for the final demo.
# DO NOT commit a real password: replace the placeholder locally only.
# ---------------------------------------------------------------------------
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "clubdb"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("Thandie&Walker1", "Thandie&Walker1"),
}

MEMBERSHIP_SELECT = """
    SELECT m.MembershipID, s.StudentID, s.Name, c.ClubID, c.ClubName,
           m.MemberRole, m.MembershipStatus, m.JoinDate
    FROM Membership m
    JOIN Student s ON m.StudentID = s.StudentID
    JOIN Club c ON m.ClubID = c.ClubID
"""


def run_query(sql, params=None, fetch=True):
    """Open a connection, run one statement, commit, close. Returns (cols, rows)."""
    conn = psycopg.connect(**DB_CONFIG)
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        cols, rows = [], []
        if fetch and cur.description:
            cols = [d.name for d in cur.description]
            rows = cur.fetchall()
        conn.commit()
        count = cur.rowcount
        cur.close()
        return cols, rows, count
    finally:
        conn.close()


class ClubApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Campus Club and Event Management System")
        self.geometry("1000x640")
        self.clubs = {}  # display text -> ClubID
        self.build_ui()
        self.load_clubs()
        self.view_records()

    # ------------------------------------------------------------------ UI
    def build_ui(self):
        ttk.Label(self, text="Campus Club and Event Management System",
                  font=("Helvetica", 16, "bold")).pack(pady=(10, 4))

        form = ttk.LabelFrame(self, text="Membership Details")
        form.pack(fill="x", padx=10, pady=6)

        self.var_mid = tk.StringVar()
        self.var_student = tk.StringVar()
        self.var_club = tk.StringVar()
        self.var_role = tk.StringVar(value="Member")
        self.var_status = tk.StringVar(value="Active")
        self.var_join = tk.StringVar()
        self.var_search = tk.StringVar()

        def field(label, widget, r, c):
            ttk.Label(form, text=label).grid(row=r, column=c * 2, sticky="e", padx=5, pady=4)
            widget.grid(row=r, column=c * 2 + 1, sticky="w", padx=5, pady=4)

        field("Membership ID (auto):", ttk.Entry(form, textvariable=self.var_mid,
                                                 state="readonly", width=12), 0, 0)
        field("Student ID:", ttk.Entry(form, textvariable=self.var_student, width=12), 0, 1)
        self.club_box = ttk.Combobox(form, textvariable=self.var_club,
                                     state="readonly", width=30)
        field("Club:", self.club_box, 0, 2)
        field("Role:", ttk.Combobox(form, textvariable=self.var_role, state="readonly",
                                    values=["Member", "Officer"], width=12), 1, 0)
        field("Status:", ttk.Combobox(form, textvariable=self.var_status, state="readonly",
                                      values=["Active", "Inactive"], width=12), 1, 1)
        field("Join date (YYYY-MM-DD, blank = today):",
              ttk.Entry(form, textvariable=self.var_join, width=14), 1, 2)

        search = ttk.LabelFrame(self, text="Search (student name, student ID, or club name)")
        search.pack(fill="x", padx=10, pady=6)
        ttk.Entry(search, textvariable=self.var_search, width=40).pack(side="left", padx=8, pady=6)
        ttk.Button(search, text="Search", command=self.search_records).pack(side="left", padx=4)

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", padx=10, pady=4)
        for text, cmd in [
            ("View Records", self.view_records),
            ("Add New", self.add_membership),
            ("Update Selected", self.update_membership),
            ("Delete Selected", self.delete_membership),
            ("Event Report", self.event_report),
            ("Club Member Counts", self.club_counts_report),
            ("Clear Form", self.clear_form),
            ("Exit", self.destroy),
        ]:
            ttk.Button(buttons, text=text, command=cmd).pack(side="left", padx=3)

        out = ttk.LabelFrame(self, text="Results")
        out.pack(fill="both", expand=True, padx=10, pady=6)
        self.tree = ttk.Treeview(out, show="headings", selectmode="browse")
        yscroll = ttk.Scrollbar(out, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(out, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        yscroll.pack(side="right", fill="y")
        xscroll.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.status = tk.StringVar(value="Ready.")
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    # ------------------------------------------------------------- helpers
    def show(self, cols, rows, message):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = cols
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=max(90, 900 // max(len(cols), 1)), anchor="w")
        for row in rows:
            self.tree.insert("", "end", values=[str(v) for v in row])
        self.status.set(message)

    def db_error(self, e):
        if isinstance(e, errors.UniqueViolation):
            msg = "That record already exists (duplicate student/club membership)."
        elif isinstance(e, errors.ForeignKeyViolation):
            msg = "Invalid Student ID or Club: the referenced record does not exist."
        elif isinstance(e, errors.CheckViolation):
            msg = "A value violated a database constraint."
        else:
            msg = f"Database error: {e}"
        messagebox.showerror("Error", msg)
        self.status.set(msg)

    def load_clubs(self):
        try:
            _, rows, _ = run_query("SELECT ClubID, ClubName FROM Club ORDER BY ClubID")
            self.clubs = {f"{cid} - {name}": cid for cid, name in rows}
            self.club_box["values"] = list(self.clubs)
            if self.clubs:
                self.club_box.current(0)
        except psycopg.Error as e:
            self.db_error(e)

    def on_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        cols = self.tree["columns"]
        if "membershipid" not in [c.lower() for c in cols]:
            return  # a report row, not a membership row
        vals = dict(zip(cols, self.tree.item(sel[0])["values"]))
        self.var_mid.set(vals["membershipid"])
        self.var_student.set(vals["studentid"])
        self.var_role.set(vals["memberrole"])
        self.var_status.set(vals["membershipstatus"])
        self.var_join.set(vals["joindate"])
        for text, cid in self.clubs.items():
            if cid == vals["clubid"]:
                self.var_club.set(text)

    def clear_form(self):
        for v in (self.var_mid, self.var_student, self.var_join, self.var_search):
            v.set("")
        self.var_role.set("Member")
        self.var_status.set("Active")
        if self.clubs:
            self.club_box.current(0)

    # ------------------------------------------------------------- actions
    def view_records(self):
        """1. View Records"""
        try:
            cols, rows, _ = run_query(MEMBERSHIP_SELECT + " ORDER BY m.MembershipID")
            self.show(cols, rows, f"{len(rows)} membership record(s) shown.")
        except psycopg.Error as e:
            self.db_error(e)

    def search_records(self):
        """2. Search (parameterized)"""
        text = self.var_search.get().strip()
        if not text:
            messagebox.showinfo("Search", "Enter a student name, student ID, or club name.")
            return
        sql = MEMBERSHIP_SELECT + """
            WHERE s.Name ILIKE %s OR c.ClubName ILIKE %s OR CAST(s.StudentID AS TEXT) = %s
            ORDER BY m.MembershipID
        """
        try:
            cols, rows, _ = run_query(sql, (f"%{text}%", f"%{text}%", text))
            self.show(cols, rows, f"{len(rows)} match(es) for '{text}'.")
            if not rows:
                messagebox.showinfo("Search", "No matching records found.")
        except psycopg.Error as e:
            self.db_error(e)

    def add_membership(self):
        """3. Insert"""
        sid = self.var_student.get().strip()
        if not sid.isdigit():
            messagebox.showwarning("Input", "Student ID must be a whole number.")
            return
        club = self.clubs.get(self.var_club.get())
        if not club:
            messagebox.showwarning("Input", "Choose a club.")
            return
        sql = """
            INSERT INTO Membership (MembershipID, StudentID, ClubID, JoinDate,
                                    MemberRole, MembershipStatus)
            SELECT COALESCE(MAX(MembershipID), 0) + 1, %s, %s,
                   COALESCE(NULLIF(%s, '')::date, CURRENT_DATE), %s, %s
            FROM Membership
        """
        try:
            run_query(sql, (int(sid), club, self.var_join.get().strip(),
                            self.var_role.get(), self.var_status.get()), fetch=False)
            self.view_records()
            self.status.set("Membership added and saved to the database.")
            messagebox.showinfo("Success", "Membership added.")
        except psycopg.Error as e:
            self.db_error(e)

    def update_membership(self):
        """4a. Update"""
        mid = self.var_mid.get()
        if not mid:
            messagebox.showwarning("Update", "Select a membership row in the table first.")
            return
        sql = "UPDATE Membership SET MemberRole = %s, MembershipStatus = %s WHERE MembershipID = %s"
        try:
            _, _, n = run_query(sql, (self.var_role.get(), self.var_status.get(), int(mid)), fetch=False)
            self.view_records()
            self.status.set(f"Updated {n} record(s) and saved to the database.")
            messagebox.showinfo("Success", f"Membership {mid} updated.")
        except psycopg.Error as e:
            self.db_error(e)

    def delete_membership(self):
        """4b. Delete"""
        mid = self.var_mid.get()
        if not mid:
            messagebox.showwarning("Delete", "Select a membership row in the table first.")
            return
        if not messagebox.askyesno("Confirm", f"Delete membership {mid}?"):
            return
        try:
            _, _, n = run_query("DELETE FROM Membership WHERE MembershipID = %s", (int(mid),), fetch=False)
            self.clear_form()
            self.view_records()
            self.status.set(f"Deleted {n} record(s) and saved to the database.")
        except psycopg.Error as e:
            self.db_error(e)

    def event_report(self):
        """5. JOIN / Report: events with club, venue, and registration counts"""
        sql = """
            SELECT e.EventName, e.EventDate, e.EventTime, c.ClubName,
                   l.BuildingName || ' ' || l.RoomNumber AS Venue, l.Capacity,
                   COUNT(r.RegistrationID) AS Registered
            FROM Event e
            JOIN Club c ON e.ClubID = c.ClubID
            JOIN Location l ON e.LocationID = l.LocationID
            LEFT JOIN Registration r ON r.EventID = e.EventID
                                    AND r.AttendanceStatus <> 'Canceled'
            GROUP BY e.EventID, c.ClubID, l.LocationID
            ORDER BY e.EventDate
        """
        try:
            cols, rows, _ = run_query(sql)
            self.show(cols, rows, "Event report: events, hosting club, venue, and registrations.")
        except psycopg.Error as e:
            self.db_error(e)

    def club_counts_report(self):
        """Extra report: members per club"""
        sql = """
            SELECT c.ClubName, COUNT(m.StudentID) AS TotalMembers
            FROM Club c
            LEFT JOIN Membership m ON c.ClubID = m.ClubID
            GROUP BY c.ClubName
            ORDER BY TotalMembers DESC
        """
        try:
            cols, rows, _ = run_query(sql)
            self.show(cols, rows, "Club member counts.")
        except psycopg.Error as e:
            self.db_error(e)


if __name__ == "__main__":
    ClubApp().mainloop()
