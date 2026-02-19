from tkinter import *
from tkinter import ttk
from tkinter import colorchooser
# default values
canvas_size = 600
cell_size = 5
delay = 1
bg_colour = "#ffffff"
colours = [bg_colour, "#000000"]
default_rules = [(1, 1), (-1, 0)]

grid_size = canvas_size // cell_size
grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]

paused = False

def ensureRulesLengthForAnt(rules):
    # if the length of the rules is less than whats needed it will add a default rule
    while len(rules) < len(colours):
        rules.append((1, 0))
    # if rules is too long it will delete anything after the index of the length
    if len(rules) > len(colours):
        del rules[len(colours):]

def resetGrid():
    global grid, grid_size
    grid_size = canvas_size // cell_size
    grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]



def addAnt(ant):
    ensureRulesLengthForAnt(ant.rules)
    ants.append(ant)

#deletes an ant
def removeAnt(ant):
    if ant in ants:
        ants.remove(ant)


def applyAllRules(frames):
    # applies all the rules to every ant
    for tuple in frames:
        frame = tuple[1]
        frame.applyAllRules()

#ant class
class Ant:
    def __init__(self,start_pos, direction, rules=None):
        self.start_pos = start_pos
        self.start_dir = direction
        self.dir = direction
        self.rules = list(rules) if rules else list(default_rules)
        ensureRulesLengthForAnt(self.rules)
        self.reset()
        self.new_colour = 0


    def step(self):
        # makes sure x and y arent out of the grid
        self.x = self.x % grid_size
        self.y = self.y % grid_size
        # gets current colour from the grid the looks for the rule associated
        colour = grid[self.y][self.x]
        turn, new_col = self.rules[colour]
        grid[self.y][self.x] = new_col
        self.dir = (self.dir + turn) % 4
        self.new_colour = new_col

        #up
        if self.dir == 0:
            self.y = (self.y - 1) % grid_size
        #right
        elif self.dir == 1:
            self.x = (self.x + 1) % grid_size
        #down
        elif self.dir == 2:
            self.y = (self.y + 1) % grid_size
        #left
        elif self.dir == 3:
            self.x = (self.x - 1) % grid_size
    def reset(self):
        global grid_size
        if self.start_pos == "Center":
            self.x = grid_size//2
            self.y = grid_size//2
        elif self.start_pos == "Top":
            self.x = grid_size//2
            self.y = grid_size//5
        elif self.start_pos == "Top Left":
            self.x = grid_size//5
            self.y = grid_size//5
        elif self.start_pos == "Top Right":
            self.x = grid_size - (grid_size//5)
            self.y = grid_size//5
        elif self.start_pos == "Bottom":
            self.x = grid_size//2
            self.y = grid_size - (grid_size//5)
        elif self.start_pos == "Bottom Left":
            self.x = grid_size//5
            self.y = grid_size - (grid_size//5)
        elif self.start_pos == "Bottom Right":
            self.x = grid_size - (grid_size//5)
            self.y = grid_size - (grid_size//5)
        elif self.start_pos == "Right":
            self.x = grid_size//2
            self.y = grid_size - (grid_size//5)
        elif self.start_pos == "Left":
            self.x = grid_size//5
            self.y = grid_size//2
        else:
            self.x = grid_size//2
            self.y = grid_size//2
        self.dir = self.start_dir



#makes a class with a frame for each rule for each ant
class RuleFrame(Frame):
    #takes in the ant frame (parent), ant object it controls (ant) and rule index it controls
    def __init__(self, parent, ant, rule_index,update_callback):
        #makes the frame
        super().__init__(parent, padx=3,pady=3, relief="groove")
        self.ant = ant
        self.rule_index = rule_index
        self.update_callback = update_callback
        #gets the rule
        turn_direction, new_colour = self.ant.rules[rule_index]

        #Button to display and change the colour
        self.colour_button = Button(self, width=2, background=colours[rule_index],command=self.changeColour)
        self.colour_button.grid(row=1, column=0, padx=(0,6))

        # Label to tell the user which colour the rule is for
        Label(self, text=f"When Colour Is:").grid(row=0, column=0,columnspan=5, sticky="w")

        # Turn label
        Label(self, text="Move:").grid(row=1, column=4, sticky="w")
        #makes the variable for the combobox
        self.chosen_turn = StringVar(value=self.valToTurn(turn_direction))
        # possible turning options
        turn_options = [
            "Left","Right","Back","Forward"
        ]
        # makes a dropdown list to choose start direction and sets it to Up by default
        self.turn_combo = ttk.Combobox(self, values=turn_options, textvariable=self.chosen_turn, width = 7, state="readonly")
        self.turn_combo.grid(row=1,column=5,sticky="w")

        # makes the normal value
        self.new_col_var = IntVar(value=new_colour)
        # change colour label
        Label(self, text="Change colour to:").grid(row=1, column=1, sticky="w")
        #function to update the colour preview live
        def previewNewColour():
            index = int(self.new_col_var.get())
            new_colour_label["bg"] = colours[index]
        # spinbox to change which colour it changes too
        Spinbox(self, from_=0, to=len(colours)-1, textvariable=self.new_col_var,command=previewNewColour, width=4, state="readonly").grid(row=1, column=2)
        # label to preview new colour
        new_colour_label = Label(self,bg=colours[new_colour],width=2,height=1)
        new_colour_label.grid(row=1,column=3)

    # translates the chosen value of the combobox to the corresponding value for rule notation
    def turnToVal(self):
        str_var = self.chosen_turn.get()
        if str_var == "Left":
            return -1
        elif str_var == "Right":
            return 1
        elif str_var == "Back":
            return 2
        elif str_var == "Forward":
            return 0
    
    # function just to set the first direction
    def valToTurn(self,direction):
        if direction == 1:
            return "Left"
        elif direction == -1:
            return "Right"
        elif direction == 2:
            return "Around"
        elif direction == 0:
            return "None"


    # returns the new turn and colour values from the spinboxes
    def getValues(self):
        return self.turnToVal(), int(self.new_col_var.get())
    
    def changeColour(self):
        # makes the user choose the colour on click
        new_col = colorchooser.askcolor(title="Choose colour")
        new_col = new_col[1]
        # adds the new colour to the array
        colours[self.rule_index] = new_col
        self.update_callback()


    
# class for controlling an ant and all rule objects for it
class AntSettingsFrame(Frame):
    #remove callback points to method in ant manager frame to remove ant
    def __init__(self, parent, ant, remove_callback,colours_callback):
        #makes the frame
        super().__init__(parent, padx=8,pady=8, relief="ridge")
        self.ant = ant
        self.remove_callback = remove_callback
        self.colours_callback = colours_callback

        # Label for ant 
        Label(self, text=f"Ant", font=(9)).grid(row=0, column=0, sticky="w")
        #possible starting positions
        pos_options = [
            "Center","Top","Top Left","Top Right","Bottom","Bottom Left","Bottom Right","Right","Left"
        ]
        # makes variable to track starting direction
        self.chosen_pos = StringVar()
        # makes a dropdown list to choose start position and sets it to center by default
        self.start_pos = ttk.Combobox(self, values=pos_options, textvariable=self.chosen_pos, width = 12, state="readonly")
        self.start_pos.grid(row=0,column=1,sticky="w")
        self.start_pos.current(pos_options.index(ant.start_pos))
        # possible start direction
        dir_options = [
            "Up","Right","Down","Left"
        ]
        # makes variable to track starting direction
        self.chosen_dir = StringVar()
        # makes a dropdown list to choose start direction and sets it to Up by default
        self.start_dir = ttk.Combobox(self, values=dir_options, textvariable=self.chosen_dir, width = 12, state="readonly")
        self.start_dir.grid(row=0,column=2,sticky="w")
        self.start_dir.current(ant.start_dir)
        # button to delete the ant
        Button(self, text="Remove", command=self.removeSelf).grid(row=0, column=3, sticky="w")

        #makes a frame to hold the frames of the rules
        self.rules_frame = Frame(self)
        self.rules_frame.grid(row=1, column=0, columnspan=4)

        # makes an array for the rules frames to be stored in
        self.rule_frames = []
        self.rebuildRules()

        # button to apply all the rules to an ant
        Button(self, text="Apply All Rules", command=self.applyAllRules).grid(row=2, column=0, columnspan=5, pady=4)

    def removeSelf(self):
        self.remove_callback(self)


    def rebuildRules(self):
        # .winfo_children() gives a list of all widgets in the frame
        # for loop destroys every widget in the frame for it to be rebuilt
        for widget in self.rules_frame.winfo_children():
            widget.destroy()
        # gets rid of all the rule frames
        self.rule_frames=[]
        ensureRulesLengthForAnt(self.ant.rules)
        # len(colours gives number of rules)
        for i in range(len(colours)):
            #makes a new instance of the rule frame class
            rule = RuleFrame(self.rules_frame, self.ant, i, self.updateColours)
            # .pack is used because I dont know how many there will be
            rule.pack(fill="x", pady=2)
            #adds it to the rule frames list
            self.rule_frames.append(rule)

    # translates the direction combobox to the coresponding value for direction
    def getDirection(self):
        new_dir = self.chosen_dir.get()
        if new_dir == "Up":
            return 0
        elif new_dir == "Right":
            return 1
        elif new_dir == "Down":
            return 2
        elif new_dir == "Left":
            return 3
    def applyAllRules(self):
        new_pos = self.chosen_pos.get()

        new_rules = []
        # loops through all the rule frames for the ant
        for frame in self.rule_frames:
            #runs the get_values() method from the rules class
            rule = frame.getValues()
            new_rules.append(rule)
        # updates ants rules
        self.ant.rules = new_rules
        self.ant.start_pos = new_pos
        self.ant.start_dir = self.getDirection()
    
    def updateColours(self):
        self.colours_callback()


# class to hold all ant settings frames
class AntManagerFrame(Frame):
    def __init__(self, parent):
        # makes the frame
        super().__init__(parent, padx=8,pady=8)
        self.ant_frames = []

        # ant settings label
        Label(self, text="Ant Settings", font=(11)).grid(row=0,column=0)
        #button to add ants
        Button(self, text="Add Ant", command=self.addAnt).grid(row=1,column=0,pady=4)
        # button the add rules
        Button(self, text="Add Rule (new colour)", command=self.addRule).grid(row=2,column=0,pady=8)

        # makes a canvas to store the frame as a frame cant be scrolled
        self.canvas = Canvas(self, width=300, height=500)
        self.scrollbar = Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.container = Frame(self.canvas)

        # updates the scroll size
        def newSize(event):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        # Link canvas and frame
        self.container.bind(
            # configure means when the contents of the fram changes
            "<Configure>",
            newSize
        )
        # makes a canvas window to store the frame
        self.canvas.create_window((0, 0), window=self.container, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.grid(row=3, column=0)
        self.scrollbar.grid(row=3, column=1, sticky="ns")



    # adds an ant
    def addAnt(self):
        rules_copy = []
        # goes through the tuples in the the default rules and copies them to rules_copy
        # cant just use default_rules as rules_copy would just point to the defaults
        for rule in default_rules:
            rules_copy.append(rule)
        ensureRulesLengthForAnt(rules_copy)
        # makes an instance of the ant
        ant = Ant("Center", 0, rules_copy)
        addAnt(ant)
        self.addAntFrame(ant)


    def addAntFrame(self, ant):
        # creates instance of ant settings
        frame = AntSettingsFrame(self.container, ant, self.removeAntFrame,self.updateColours)
        frame.pack(pady=4)
        # adds it to array as a tuple with frist index of ant object and second index of ant frame
        self.ant_frames.append((ant, frame))

    def removeAntFrame(self, frame):
        #searchs through the list of existing ants linear search
        for tuple in list(self.ant_frames):
            ant = tuple[0]
            ant_frame = tuple[1]
            if ant_frame == frame:
                # destroys the frame
                ant_frame.destroy()
                #removes it from list of frames
                self.ant_frames.remove((ant, ant_frame))
                #removes the ant from the manager
                removeAnt(ant)
                break

    
    def addRule(self):
        # makes the user choose the colour on click
        new_col = colorchooser.askcolor(title="Choose colour")
        new_col = new_col[1]
        # adds the new colour to the array
        colours.append(new_col)
        # adds the new rule to each ant and rebuilds the frames for each ant
        for tuple in self.ant_frames:
            ant = tuple[0]
            frame = tuple[1]
            ant.rules.append((1, 0))
            frame.rebuildRules()
    
    def updateColours(self):
        for tuple in self.ant_frames:
            frame = tuple[1]
            for rule in frame.rule_frames:
                rule.colour_button["bg"] = colours[rule.rule_index]

# top settings
class TopControlFrame(Frame):
    def __init__(self, parent, manager_frame, update_canvas_func):
        # makes the frame
        super().__init__(parent, padx=6,pady=6)

        self.manager_frame = manager_frame
        self.update_canvas_func = update_canvas_func


        # tkinter variables for the three
        self.canvas_var = IntVar(value=canvas_size)
        self.cell_var = IntVar(value=cell_size)
        self.delay_var = IntVar(value=delay)

        # canvas size label
        Label(self, text="Window Size:").grid(row=0, column=0)
        # spinbox for the canvas Size
        Spinbox(self, from_=200, to=750 ,textvariable=self.canvas_var, width=4,state="readonly").grid(row=0, column=1)
        # cell size label
        Label(self, text="Ant Size:").grid(row=0, column=2)
        # cell size spinbox
        Spinbox(self, from_=1, to=750, textvariable=self.cell_var, width=6,state="readonly").grid(row=0, column=3)
        # delay label
        Label(self, text="Step Delay (ms):").grid(row=0, column=4)
        # delay spinbox
        Spinbox(self, from_=1, to=60000, textvariable=self.delay_var, width=6,state="readonly").grid(row=0, column=5)
        # apply settings button linked to appy settings function
        Button(self, text="Apply Settings", command=self.applySettings).grid(row=0, column=6, padx=(8,0))
        # apply settings button linked to appy settings function
        self.pause_button = Button(self, text="Pause", command=self.pause)
        self.pause_button.grid(row=0, column=7, padx=8)

    def applySettings(self):
        global canvas_size, cell_size, delay
        # Apply all ant rules before reset
        applyAllRules(self.manager_frame.ant_frames)
        #gets values
        canvas_size = int(self.canvas_var.get())
        cell_size = int(self.cell_var.get())
        delay = int(self.delay_var.get())
        #runs create canvas
        self.update_canvas_func()
    
    def pause(self):
        global paused
        if paused: 
            paused = False
            self.pause_button["text"]="Pause"
        elif not paused : 
            paused = True
            self.pause_button["text"]="Play"


def firstDraw(): 
    global turmite_canvas, visual, grid, grid_size, content_frame 
    # goes through all widgets and checks if it is the canvas for the turmite 
    for widget in content_frame.grid_slaves(): 
        if isinstance(widget, Canvas): 
            widget.destroy() 
    # resets the grid array 
    resetGrid() 
    for ant in ants: 
        ant.reset() 
    # makes the starting image 
    visual = PhotoImage(width=canvas_size, height=canvas_size) 
    visual.put(colours[0], to=(0,0,canvas_size,canvas_size)) 
    # makes the canvas 
    turmite_canvas = Canvas(content_frame, height=canvas_size, width=canvas_size, bg=bg_colour) 
    turmite_canvas.grid(row=1, column=1) 
    turmite_canvas.create_image(0,0,image=visual, anchor="nw") 

def update():
    global window
    if not paused:
        # loops through all the ants and updates the grid
        for ant in ants: 
            #gets current position of the ant
            x = ant.x 
            y = ant.y 
            #moves the ant
            ant.step() 
            colour = colours[ant.new_colour]
            #sets the pixels at grid position to new colour at size of cellsize
            visual.put(colour,to=(x*cell_size,y*cell_size,(x+1)*cell_size,(y+1)*cell_size)) 
    #loops infinitely
    window.after(delay,update)

def setupSettings(parentWindow,content_Frame=None): 
    global window, ants, turmite_canvas, visual, content_frame 
    window = parentWindow 
    content_frame = content_Frame if content_Frame else parentWindow 
    ants = [] 

ants = []
if __name__ == "__main__":

    # main window
    window = Tk()
    window.title("Turmite simulation")
    # calls the manager frame class and grids it
    manager_frame = AntManagerFrame(window)
    manager_frame.grid(row=1, column=0, sticky="n")

    # calls the top controls frame class
    top_controls = TopControlFrame(window, manager_frame, update_canvas_func=firstDraw)
    top_controls.grid(row=0, column=0, columnspan=2, sticky="we")
    
    firstDraw()

    update()
    window.mainloop()