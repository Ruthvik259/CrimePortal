import sqlite3
from uuid import uuid4
from textual.binding import Binding
from textual.screen import Screen
from textual.app import App,ComposeResult
from textual.widgets import Footer, Header, Button, Label, Select, Input, Checkbox, DataTable, Static
from textual.containers import VerticalScroll, Horizontal


class Homepage(Screen):
        CSS_PATH=("CrimePortalFinal.css")

        def compose(self) -> ComposeResult:
            yield Header()
            yield Footer()
            yield Label('''
  ____        _                                                      _    _                                        _           _ 
 / ___| _ __ (_) _ __ ___    ___     _ __   ___  _ __    ___   _ __ | |_ (_) _ __    __ _      _ __    ___   _ __ | |_   __ _ | |
| |    | '__|| || '_ ` _ \  / _ \   | '__| / _ \| '_ \  / _ \ | '__|| __|| || '_ \  / _` |    | '_ \  / _ \ | '__|| __| / _` || |
| |___ | |   | || | | | | ||  __/   | |   |  __/| |_) || (_) || |   | |_ | || | | || (_| |    | |_) || (_) || |   | |_ | (_| || |
 \____||_|   |_||_| |_| |_| \___|   |_|    \___|| .__/  \___/ |_|    \__||_||_| |_| \__, |    | .__/  \___/ |_|    \__| \__,_||_|
                |_|                                 |___/     |_|''',classes="title")
        
            yield Label('''Welcome to the National Cyber Crime Reporting Portal.
This platform is an initiative to facilitate victims/complainants in reporting cyber crime complaints online.
This portal caters to complaints regarding Online Harassment, Financial Fraud, Data Theft, Ransomware, and Social Media crimes.''',classes="info")
    
            yield Horizontal(
                Button("Register a complaint",id="Register_button"),
                Button("Track your complaint",id="Track_button"),
                id="Choice_button"
            )
    
        def on_button_pressed(self, event: Button.Pressed) -> None:
        
            if event.button.id == "Register_button":
                self.notify("Redirecting to Registration Form...")
                self.app.push_screen(RegisterComplaint())
            
            elif event.button.id == "Track_button":
                self.notify("Redirecting to Tracking System...")
                self.app.push_screen(TrackScreen())

class TrackScreen(Screen):
    CSS_PATH = ("CrimePortalFinal.css")
    BINDINGS = [Binding("p", "go_back", "Previous", priority=True)]

    def __init__(self, db_path: str = "CrimeDatabase.db") -> None:
        super().__init__()
        self.db_path = db_path

    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()
        yield Label('''
 _____                   _        ____                           _         _         _    
|_   _|_ __  __ _  ___  | | __   / ___|  ___   _ __ ___   _ __  | |  __ _ (_) _ __  | |_  
  | | | '__|/ _` |/ __| | |/ /  | |     / _ \ | '_ ` _ \ | '_ \ | | / _` || || '_ \ | __| 
  | | | |  | (_| || (__ |   <   | |___ | (_) || | | | | || |_) || || (_| || || | | || |_  
  |_| |_|   \__,_| \___||_|\_\   \____| \___/ |_| |_| |_|| .__/ |_| \__,_||_||_| |_| \__| 
                                                         |_|                              
        ''', classes="Track_Head")
        
        yield Label("Track your complaint using your ID or Phone Number.", classes="info")
        
        yield Select(
            options=[("Acknowledgement ID", "id"),
                ("Registered Phone Number", "phone")],
            prompt="Choose tracking method", 
            id="method_select"
        )

        yield Input(placeholder="Enter details here...", id="search_input")
        with Horizontal(classes="button_row"):
            yield Button("Search Records", id="search_btn", variant="success")
            yield Button("Clear All", id="clear_btn", variant="error")

        yield Label("Search Results:", classes="id_label")
        table = DataTable(id="results_table", cursor_type="row")
        table.zebra_stripes = True
        table.add_columns("ID", "Category", "Date", "Time", "State", "Mobile")
        yield table
        
        yield Static("Total Found: 0", id="status_msg")

    def get_db(self):
        return sqlite3.connect(self.db_path)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "clear_btn":
            self.query_one("#search_input").value = ""
            self.query_one("#results_table").clear()
            self.query_one("#status_msg").update("Total Found: 0")
            return

        if event.button.id == "search_btn":
            method = self.query_one("#method_select").value
            term = self.query_one("#search_input").value.strip()

            if not method or not term:
                return

            conn = self.get_db()
            cur = conn.cursor()
            
            if method == "id":
                cur.execute(f"SELECT id, Category, DateofIncident, TimeOfIncident_Hour, State, s_mno FROM complaints WHERE id='{term}'")
            else:
                cur.execute(f"SELECT id, Category, DateofIncident, TimeOfIncident_Hour, State, s_mno FROM complaints WHERE r_mno='{term}'")
            
            rows = cur.fetchall()
            conn.close()
            table = self.query_one("#results_table")
            table.clear()
            for row in rows:
                table.add_row(*row)
            
            self.query_one("#status_msg").update(f"Total Found: {len(rows)}")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        table = self.query_one(DataTable)
        row_values = table.get_row(event.row_key)
        complaint_id = row_values[0]
        self.app.push_screen(ComplaintDetails(complaint_id))

    def action_go_back(self) -> None:
        self.app.pop_screen()

class ComplaintDetails(Screen):
    CSS_PATH = "CrimePortalFinal.css"
    
    def __init__(self, complaint_id: str, db_path: str = "CrimeDatabase.db") -> None:
        super().__init__()
        self.complaint_id = complaint_id
        self.db_path = db_path

    def fetch_details(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM complaints WHERE id = ?", (self.complaint_id,))
        row = cur.fetchone()
        conn.close()
        return row

    def compose(self) -> ComposeResult:
        row = self.fetch_details()
        yield Header()
        yield Footer()
        
        if not row:
            yield Label("Error: Complaint not found.", classes="error")
            yield Button("Back", id="back_btn")
            return

        with VerticalScroll(id="details_scroll"):
            yield Label(f"COMPLAINT RECORD #{row['id']}", classes="displaytitle")
            
            yield Label("Incident Information", classes="header")
            with Horizontal(classes="detail_row"):
                yield Label(f"Category: {row['Category']}", classes="item")
                yield Label(f"Date: {row['DateofIncident']}", classes="item")
            with Horizontal(classes="detail_row"):
                yield Label(f"Time: {row['TimeOfIncident_Hour']}:{row['TimeOfIncident_Min']}", classes="item")
                yield Label(f"State: {row['State']}", classes="item")
            yield Label(f"Place: {row['Place']}", classes="details")

            yield Label("Suspect Information", classes="header")
            with Horizontal(classes="detail_row"):
                yield Label(f"Name: {row['S_Name']}", classes="item")
                yield Label(f"Age: {row['S_age']}", classes="item")
            with Horizontal(classes="detail_row"):
                yield Label(f"Phone: {row['s_mno']}", classes="item")
                yield Label(f"Email: {row['s_mail']}", classes="item")
            yield Label(f"Description: {row['s_description']}", classes="details")

            yield Label("Victim Information", classes="header")
            with Horizontal(classes="detail_row"):
                yield Label(f"Name: {row['v_Name']}", classes="item")
                yield Label(f"Age: {row['v_age']}", classes="item")
            yield Label(f"Occupation: {row['v_occupation']}", classes="details")

            yield Label("Reporter Information", classes="header")
            with Horizontal(classes="detail_row"):
                yield Label(f"Name: {row['r_name']}", classes="item")
                yield Label(f"Phone: {row['r_mno']}", classes="item")
            yield Label(f"Email: {row['r_mail']}", classes="details")

            yield Button("Back to Tracking", id="back_btn", variant="primary", classes="bottom_btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back_btn":
            self.app.pop_screen()

class RegisterComplaint(Screen):
    CSS_PATH=("CrimePortalFinal.css")
    BINDINGS=[Binding("p", "Goback", "Previous", priority=True, tooltip="Go to Home Page")]
    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()
        with VerticalScroll(id="main_scroll"):
            yield Label('''
 ____                _       _                   ____                           _         _         _   
|  _ \   ___   __ _ (_) ___ | |_   ___  _ __    / ___|  ___   _ __ ___   _ __  | |  __ _ (_) _ __  | |_ 
| |_) | / _ \ / _` || |/ __|| __| / _ \| '__|  | |     / _ \ | '_ ` _ \ | '_ \ | | / _` || || '_ \ | __|
|  _ < |  __/| (_| || |\__ \| |_ |  __/| |     | |___ | (_) || | | | | || |_) || || (_| || || | | || |_ 
|_| \_\ \___| \__, ||_||___/ \__| \___||_|      \____| \___/ |_| |_| |_|| .__/ |_| \__,_||_||_| |_| \__|
              |___/                                                     |_|                             
                                                ''',classes="Reg_Head")
            yield Label('''WARNING:
1)Filing a false police report is a punishable offense under the law. All complaints are subject to verification.
2)All the blanks with * are compulsary.
            ''',classes='reg_info')
            yield Label("Category of Complaint*:",classes="complainttype")
            yield Select(
                options=[
                    ("Robbery / Burglary", "theft"),
                    ("Assault", "assault"),
                    ("Financial Fraud", "fraud"),
                    ("Cyber Bullying / Harrasment", "bullying"),
                    ("Identity Theft / Impersonation", "identity"),
                    ("Data Breach / Hacking", "hacking"),
                    ("Sexual Offences", "sexual"),
                    ("Other", "other")
                ],
                prompt="Select Category...", id="crimetype"
            )
            yield Input(placeholder="Please provide any additional information about the incident...")
            yield Label("Date of Incident*:", classes="dateofincident")
            with Horizontal(id="datecontainer"):
                yield Select(
                options=[(str(d), str(d)) for d in range(1, 32)],
                prompt="Day",
                id="day"
                )
                yield Select(
                    options=[
                        ("January", "01"), ("February", "02"), ("March", "03"),
                        ("April", "04"), ("May", "05"), ("June", "06"),
                        ("July", "07"), ("August", "08"), ("September", "09"),
                        ("October", "10"), ("November", "11"), ("December", "12")
                    ],
                    prompt="Month",
                    id="month"
                )
                yield Select(
                    options=[(str(y), str(y)) for y in range(2020, 2026)],
                    prompt="Year",
                    id="year"
                )
            yield Label("Time of Incident*:", classes="timeofincident")
            with Horizontal(id="timecontainer"):
                yield Select(
                    options=[(f"{h:02d}", f"{h:02d}") for h in range(24)],
                    prompt="Hour (HH)",
                    id="hour"
                )
                yield Select(
                    options=[(f"{m:02d}", f"{m:02d}") for m in range(60)],
                    prompt="Min (MM)",
                    id="minute"
                )
            yield Label("State/UT*:",classes="complainttype")
            with Horizontal(id="placecontainer"):
                yield Select(
                options=[
            ("Andhra Pradesh", "AP"),("Lakshadweep", "LD"),("Puducherry", "PY"),
            ("Arunachal Pradesh", "AR"),("Assam", "AS"),("Bihar", "BR"),
            ("Chhattisgarh", "CG"),("Goa", "GA"),("Gujarat", "GJ"),
            ("Haryana", "HR"),("Himachal Pradesh", "HP"),("Jharkhand", "JH"),
            ("Karnataka", "KA"),("Kerala", "KL"),("Madhya Pradesh", "MP"),
            ("Maharashtra", "MH"),("Manipur", "MN"),("Meghalaya", "ML"),
            ("Mizoram", "MZ"),("Nagaland", "NL"),("Odisha", "OD"),
            ("Punjab", "PB"),("Rajasthan", "RJ"),("Sikkim", "SK"),
            ("Tamil Nadu", "TN"),("Telangana", "TG"),("Tripura", "TR"),
            ("Uttar Pradesh", "UP"),("Uttarakhand", "UK"),("West Bengal", "WB"),
            ("Andaman and Nicobar Islands", "AN"),("Chandigarh", "CH"),
            ("Dadra and Nagar Haveli and Daman and Diu", "DD"),
            ("Delhi", "DL"),("Jammu and Kashmir", "JK"),("Ladakh", "LA")
                ],
                prompt="Select Category...", id="state"
                )
                yield Input(placeholder="Place / Location", id="location")
            
            yield Label("Suspect Details:", classes="namesus")
            with Horizontal(id="susdetails"): 
                yield Input(placeholder="Enter Name or Alias...", id="susname")
                yield Input(placeholder="Enter Approximate age:", id="susage")

            yield Label("Contact Information:", classes="Contact")

            with Horizontal(classes="row"):
                yield Input(placeholder="Mobile Number", id="sus_mobile", classes="sus_mob")
                yield Input(placeholder="Email / Social Media ID", id="sus_email", classes="susmail")

            yield Label("Additional Description:", classes="addescription")
            yield Input(placeholder="Physical appearance, accent, specific remarks...", id="sus_desc")
            yield Label("", classes="spacer")

            yield Label("Victim Details:")
            with Horizontal(id="vicdetails"):
                yield Input(placeholder="Enter Name...", id="vicname")
                yield Input(placeholder="Enter Age:", id="vicage")
                yield Input(placeholder="Enter Occupation:", id="vicoccupation")

            yield Label("")
            yield Label("This section of code is not compulsary. Leave it blank if you want to report anonymously.", classes="reg_info")
            yield Label("Reporter's Contact Information:")
            with Horizontal(classes="vic_contact"):
                yield Input(placeholder="Name", classes="rep_name")
                yield Input(placeholder="Mobile Number", classes="rep_mob")
                yield Input(placeholder="Email Address",  classes="repmail")

            yield Label("", classes="spacer")
            yield Checkbox("I declare the above information is true to the best of my knowledge.",id="declaration_check",classes="declaration")
            with Horizontal(classes="bottom_action_bar"):
                yield Button("Submit Complaint", variant="primary", id="submit_btn", classes="submit_btn", disabled=True)

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        if event.checkbox.id == "declaration_check":
            submit_btn = self.query_one("#submit_btn", Button)
            submit_btn.disabled = not event.value

    def action_Goback(self)->None:
                self.app.pop_screen()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit_btn":
            self.save_to_database()
    
    def save_to_database(self):
        conn=sqlite3.connect('CrimeDatabase.db')
        cur=conn.cursor()
        cur.execute('''CREATE TABLE IF NOT EXISTS complaints(
            id TEXT PRIMARY KEY,
            Category TEXT,
            DateofIncident TEXT,
            TimeOfIncident_Hour TEXT,
            TimeOfIncident_Min TEXT,
            State TEXT,
            Place TEXT,
            S_Name TEXT,
            S_age TEXT,
            s_mno TEXT,
            s_mail TEXT,
            s_description TEXT,
            v_Name TEXT,
            v_age TEXT,
            v_occupation TEXT,
            r_name TEXT,
            r_mno TEXT,
            r_mail TEXT
            );''')
        
        id = str(uuid4())[:8]
        try:
            category = self.query_one("#crimetype").value
        except:
            category = "Not Specified"

        day = self.query_one("#day").value
        month = self.query_one("#month").value
        year = self.query_one("#year").value
        fulldate = f"{year}-{month}-{day}"

        time_h = self.query_one("#hour").value
        time_m = self.query_one("#minute").value

        state = self.query_one("#state").value
        place = self.query_one("#location").value

        s_name = self.query_one("#susname").value
        s_age = self.query_one("#susage").value
        s_mob = self.query_one("#sus_mobile").value
        s_mail = self.query_one("#sus_email").value
        s_desc = self.query_one("#sus_desc").value

        v_name = self.query_one("#vicname").value
        v_age = self.query_one("#vicage").value
        v_occ = self.query_one("#vicoccupation").value

        try:
            r_name = self.query_one(".rep_name").value
            r_mob = self.query_one(".rep_mob").value
            r_mail = self.query_one(".repmail").value
        except:
            r_name = ""
            r_mob = ""
            r_mail = ""

        sql_query = '''
            INSERT INTO complaints (
                id, Category, DateofIncident, TimeOfIncident_Hour, TimeOfIncident_Min,
                State, Place, 
                S_Name, S_age, s_mno, s_mail, s_description,
                v_Name, v_age, v_occupation,
                r_name, r_mno, r_mail
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        data=(id, category, fulldate, time_h, time_m,
            state, place,
            s_name, s_age, s_mob, s_mail, s_desc,
            v_name, v_age, v_occ,
            r_name, r_mob, r_mail)
        try:
            cur.execute(sql_query,data)
            conn.commit()
        except Exception as e:
            conn.rollback()
            conn.close()
        finally:
            self.app.push_screen(SuccessPage(complaint_id=id))

class SuccessPage(Screen):
    CSS_PATH=('CrimePortalFinal.css')

    def __init__(self, complaint_id: str, **kwargs):
        super().__init__(**kwargs)
        self.complaint_id = complaint_id

    def compose(self) -> ComposeResult:
        yield Label('''
 _____  _                    _            _____                 ____                             _    _               
|_   _|| |__    __ _  _ __  | | __ ___   |  ___|  ___   _ __   |  _ \   ___  _ __    ___   _ __ | |_ (_) _ __    __ _ 
  | |  | '_ \  / _` || '_ \ | |/ // __|  | |_    / _ \ | '__|  | |_) | / _ \| '_ \  / _ \ | '__|| __|| || '_ \  / _` |
  | |  | | | || (_| || | | ||   < \__ \  |  _|  | (_) || |     |  _ < |  __/| |_) || (_) || |   | |_ | || | | || (_| |
  |_|  |_| |_| \__,_||_| |_||_|\_\|___/  |_|     \___/ |_|     |_| \_\ \___|| .__/  \___/ |_|    \__||_||_| |_| \__, |
                                                                            |_|                                 |___/ 
                    ''',classes="overview")
        yield Label("Your complaint has been successfully registered.", classes="info")
        yield Label("Your Complaint Tracking ID:", classes="id_label")
        yield Input(value=self.complaint_id, id="id_display", disabled=True)
        yield Button("Return to Home", id="home_btn", variant="success")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "home_btn":
            self.app.pop_screen() 
            self.app.pop_screen()


        

     
class CrimeReportPortal(App):
    '''This is a class named CrimePortal which takes on atributes of app from textual module.'''
    BINDINGS = [Binding("q", "quit", "Quit", priority=True, tooltip="Close the app")]
    theme="monokai"
    def on_mount(self) -> None:
        self.push_screen(Homepage())

if __name__ == "__main__":
    app = CrimeReportPortal()
    app.run()