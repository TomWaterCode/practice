import sqlite3
from tkinter import *

import presetmenu as PM
import presetcontrol as PC

def initialiseDB():
    """
    Connects to the DB and makes a user table if it doesnt exist
    """
    #connects to DBMS
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    #.execute allows you to use sql queries
    c.execute('''CREATE TABLE IF NOT EXISTS Users(
                User_ID integer primary key,
                username text,
                password text,
                email VARCHAR(254))
                ''')
    c.execute('''CREATE TABLE IF NOT EXISTS Presets(
                Preset_ID integer primary key,
                User_ID integer references Users(User_ID),
                name text,
                config json,
                is_public boolean
                )''')
    db.commit()
    db.close()

def addUser(email,username,password,output_text):
    """
    Validates the email, username and password before adding them to SQL DB
    """
    if len(username)==0 or len(password) == 0 or len(email) == 0:
        output_text.insert(END, "All fields must be entered")
        return None
    
    if "@" and "." not in email:
        output_text.insert(END, "Invalid Email")
        return None

    #connects to DBMS
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()

    #checks if email is in use
    c.execute(f'''SELECT * FROM Users 
              WHERE email="{email}"''')
    results=c.fetchall()
    if results:
        output_text.insert(END, "Email already in use")
        return None

    #checks if username is in use
    c.execute(f'''SELECT * FROM Users
              WHERE username="{username}"''')
    results=c.fetchall()
    if results:
        output_text.insert(END, "Username already in use")
        return None

    import hashlib
    password_hashed = hashlib.sha256(password.encode()).hexdigest()

    c.execute(f'''INSERT INTO Users (username, 
              password,
              email) 
              VALUES ("{username}","{password_hashed}","{email}")''')
    
    db.commit()
    db.close()

    output_text.insert(END, "User added!")
    return True

def login(email_or_user,password,output_text):
    global profile
    """
    Validates the email or username and password and returns if its logged in
    """
    if len(email_or_user)==0 or len(password) == 0:
        output_text.insert(END, "All fields must be entered")
        return None
    
    # validates if the input is an email or a username
    if "@" and "." in email_or_user:
        is_email = True
    else:
        is_email = False
    
    #ensures email is formatted correctly
    if "@" and "." not in email_or_user and is_email:
        output_text.insert(END, "Invalid email")
        return None
    
    #connects to DBMS
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()

    import hashlib
    password_hashed = hashlib.sha256(password.encode()).hexdigest()
    if is_email:
        c.execute(f'''SELECT * FROM Users 
                WHERE email="{email_or_user}"
                AND password="{password_hashed}"''')
    
    else:
        c.execute(f'''SELECT * FROM Users 
                WHERE username="{email_or_user}" 
                AND password="{password_hashed}"''')
    result = c.fetchone()
    db.commit()
    db.close()
    if result:
        output_text.insert(END, "Users Successful")
        PM.profile = result
        PC.profile = result
        return result
    else:
        output_text.insert(END, "Invalid email/username or password")
        return None

def loginButton():
    """
    Login Popup
    """
    global login_window
    #creates a popup window and takes the control
    login_window = Toplevel(window)
    login_window.title("Login")
    login_window.grab_set()

    #Username / Email label
    Label(login_window, text="Username / Email",font=(10)).grid(row=0,column=0,padx=10, pady=10)

    # Username / Email entry box
    email_user_entrybox = Entry(login_window, width=20)
    email_user_entrybox.grid(row=1,column=0,pady=5, padx=10)

    # Password label
    Label(login_window, text="Password",font=(10)).grid(row=2,column=0,pady=5,padx=10)

    # Password entry box
    password_entrybox = Entry(login_window, width=20, show="*")
    password_entrybox.grid(row=3,column=0,pady=5,padx=10)

    # Warning box
    output_text = Text(login_window, width=15, height=3, wrap=WORD)
    output_text.grid(row=4,column=0,pady=5,padx=10)

    def submitClick():
        # Linked to Submit button and logs in
        global user
        email_user = email_user_entrybox.get()
        password = password_entrybox.get()
        #This clears text widget
        output_text.delete(0.0, END)
        user = login(email_user,password,output_text)
        popupDestroy()

    # Submit button
    Button(login_window, text="Submit", width =10, command= submitClick,pady=5).grid(row=5,column=0,pady=5,padx=10)
    
    def registerClick():
        # Opens register window instead
        login_window.grab_release()
        login_window.destroy()
        registerButton()

    # Register Button
    Button(login_window, text="Register", width =10, command= registerClick,pady=5).grid(row=6,column=0,pady=5,padx=10)

    def popupDestroy():
        login_window.grab_release()
        login_window.destroy()
    
    # when window is closed by user it gives control back to the root.
    login_window.protocol("WM_DELETE_WINDOW", popupDestroy)

    login_window.grid_anchor("center")

def registerButton():
    """
    Register Popup
    """
    global login_window
    #creates a popup window and takes control
    register_window = Toplevel(window)
    register_window.title("Register")
    register_window.grab_set()

    # Email label
    Label(register_window, text="Email",font=(10)).grid(row=0,column=0,pady=10,padx=10)

    # Email entry box
    email_entrybox = Entry(register_window, width=20)
    email_entrybox.grid(row=1,column=0,padx=10,pady=5)

    # username label
    Label(register_window, text="Username",font=(10)).grid(row=2,column=0,pady=5,padx=10)

    # username entry box
    username_entrybox = Entry(register_window, width=20)
    username_entrybox.grid(row=3,column=0,pady=5,padx=10)

    # password label
    Label(register_window, text="Password",font=(10)).grid(row=4,column=0,pady=5,padx=10)

    # password entry box
    password_entrybox = Entry(register_window, width=20)
    password_entrybox.grid(row=5,column=0,pady=5,padx=10)

    # warning box
    output_text = Text(register_window, width=15, height=3, wrap=WORD)
    output_text.grid(row=6,column=0,pady=5,padx=10)

    def submitClick():
        # linked to submit button and registers user
        email = email_entrybox.get()
        username = username_entrybox.get()
        password = password_entrybox.get()
        #This clears text widget
        output_text.delete(0.0, END)
        registered = addUser(email,username,password,output_text)
        if registered:
            loginClick()

    # submit button
    Button(register_window, text="Submit", width =10, command= submitClick,pady=5).grid(row=7,column=0,pady=5,padx=10)

  
    def loginClick():
        # opens login window
        register_window.grab_release()
        register_window.destroy()
        loginButton()

    # login button
    Button(register_window, text="Login", width =10, command= loginClick,pady=5).grid(row=8,column=0,pady=5,padx=10)

    def popupDestroy():
        register_window.grab_release()
        register_window.destroy()
    
    # when window is closed by user it gives control back to the root.
    register_window.protocol("WM_DELETE_WINDOW", popupDestroy)

    register_window.grid_anchor("center")

def setupLogin(parent,profile):
    global window, user
    window = parent
    user = profile

initialiseDB()
if __name__ =="__main__":
    # GUI
    #imports all

    window = Tk()
    window.title("Main Window")

    window.geometry("1920x1080")
    #button does something by linking to a function using command=
    Button(window, text="Login", width =10, command= loginButton,pady=5).grid(row=1,column=1,sticky="nsew")
    #keeps window open
    window.mainloop()