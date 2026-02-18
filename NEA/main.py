# Imports Tkinter for GUI
from tkinter import *
from tkinter import messagebox
# Imports the other files
import presetcontrol as PC
import langtons as LA
import presetmenu as PM
import login as log
import audio as AU

# Creates a scrollable window
class ScrollableWindow(Tk):
    def __init__(self):
        super().__init__()
        # Allow container to expand with window
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Create container and grids it
        self.container = Frame(self)
        self.container.grid(row=0, column=0, sticky="nsew")
        
        # Allows the canvas to expand
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # Create canvas and scrollbar and grids them
        self.canvas = Canvas(self.container, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scrollbar = Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        # Configure canvas to use the scrollbar
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Creates a frame in the canvas so I can still use geometry
        self.scrollable_frame = Frame(self.canvas)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="n")

        # When scrollable frame changes size, update scrollregion
        def newSize(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        self.scrollable_frame.bind("<Configure>", newSize)

        # Make the frame expand horizontally when resizing window
        def resizeCanvasWidth(event):
            canvas_width = event.width
            self.canvas.itemconfig(self.canvas_window, width=canvas_width)

        self.canvas.bind("<Configure>", resizeCanvasWidth)

    # Return the scrollable frame so other widgets can be placed inside it
    def getFrame(self):
        return self.scrollable_frame


if __name__ == "__main__":
    """
    Window setup
    """
    # makes the window as a scrollable window
    window = ScrollableWindow()
    window.title("Stim")
    
    # Get the scrollable frame to add content to and configures the grid weights
    scrollable_frame = window.getFrame()
    scrollable_frame.grid_rowconfigure(0, weight=1)
    scrollable_frame.grid_columnconfigure(0, weight=1)

    # Create a container frame for grid layout inside the scrollable frame
    content_frame = Frame(scrollable_frame)
    content_frame.grid(row=0, column=0, sticky="nsew")

    # Center the grid content by adding weights to the columns but not the rows
    content_frame.grid_columnconfigure(0, weight=1)
    content_frame.grid_columnconfigure(1, weight=1)
    content_frame.grid_rowconfigure(0, weight=0)
    content_frame.grid_rowconfigure(1, weight=0)
    content_frame.grid_rowconfigure(2, weight=0)
    content_frame.grid_rowconfigure(3, weight=0)

    """
    Login
    """

    # connects the global variables from the login file
    log.setupLogin(window)

    # makes a menu bar at the top to control the login
    menu_bar = Menu(window)
    login_menu = Menu(menu_bar,tearoff=0,bg="#8a8a8a",activebackground="#cacaca",activeforeground="Black")

    # adds the two options
    login_menu.add_command(label="Login", command=log.loginButton)
    login_menu.add_command(label="Register",command=log.registerButton)

    # attaches them to the menu
    login_cascade=menu_bar.add_cascade(label="login",menu=login_menu)

    # ensures the menu is the bar I made
    window.config(menu=menu_bar)

    """
    Langtons
    """
    # allows the global variables in langtons to work
    LA.setupSettings(window, content_frame)

    # calls the manager frame class and grids it to the scrollable content frame
    manager_frame = LA.AntManagerFrame(content_frame)
    manager_frame.grid(row=1, column=0, sticky="n")

    # calls the top controls frame
    top_controls = LA.TopControlFrame(content_frame, manager_frame, update_canvas_func=LA.firstDraw)
    top_controls.grid(row=0, column=0, columnspan=2, sticky="we")

    """
    Preset Controls
    """

    # calls the preset control frame
    preset_controller = PC.PresetControllerFrame(content_frame)
    preset_controller.grid(row=2, column=0, columnspan=2)

    """
    Preset Menu
    """

    # calls the preset viewer frame
    preset_viewer_frame = PM.PresetViewerFrame(content_frame, manager_frame, preset_controller, top_controls)
    preset_viewer_frame.grid(row=3, column=0, columnspan=2)
    
    """
    Logout
    """
    def logout():
        if log.profile == None:
            messagebox.showerror("Error","You are already logged out")
        else:
            log.profile = None
            preset_viewer_frame.updateResults()
            messagebox.showinfo("","Logged out")

    login_menu.add_command(label="Logout",command=logout)  

    """
    Audio
    """
    audio_controller = AU.AudioPlayerFrame(content_frame)
    audio_controller.grid(row=0,column=1)
    #starts the simulation
    LA.firstDraw()
    LA.update()
    window.mainloop()
