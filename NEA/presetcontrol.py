from tkinter import *
from tkinter import messagebox
import json
import sqlite3
import langtons as LA
import login as LO

#configures the ants settings into a json string
def configJson():
    preset = {
        "canvasSize": LA.canvas_size,
        "cellSize": LA.cell_size,
        "delay": LA.delay,
        "colours": LA.colours,
        "ants": []
    }
    #goes through each and then each rule to put in "ants":[]
    for ant in LA.ants:
        ant_data = {
            "startpos": ant.start_pos,
            "startdir": ant.start_dir,
            "rules": []
        }
        #goes through each rule of each and and formats it to put in "rules": []
        for rule in ant.rules:
            turn = rule[0]
            newColour = rule[1]
            ant_data["rules"].append([turn, newColour])
        preset["ants"].append(ant_data)
    #converts to json
    json_string = json.dumps(preset)
    return json_string

# returns the full preset by using the preset_id
def getPresetFull(preset_id):
    global preset
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # removes the preset
    c.execute('''SELECT * FROM Presets WHERE Preset_ID = ?''',(preset_id,))
    preset = c.fetchone()
    db.commit()
    db.close()
    return preset

# gets just the preset ID based on the settings
def getPresetID(profile,config):
    user_id = profile[0]
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # removes the preset
    c.execute('''SELECT * FROM Presets WHERE User_ID = ? AND config = ?''',(user_id,config))
    preset = c.fetchone()
    db.commit()
    db.close()
    return preset[0]

# edits the preset name in sql
def editPresetName(preset,preset_name):
    #gets Presets.PresetID
    preset_id = preset[0]
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # updates the presets name
    c.execute('''UPDATE Presets SET name = ? WHERE Preset_id = ? ''',(preset_name,preset_id))
    db.commit()
    db.close()

# edits the preset json in sql
def editPresetConfig(preset,jsonString):
    #gets Presets.PresetID
    preset_id = preset[0]
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # updates the presets settings
    c.execute('''UPDATE Presets SET config = ? WHERE Preset_id = ? ''',(jsonString,preset_id))
    db.commit()
    db.close()

# edits preset visibility in sql
def editPresetVisiblity(preset,visibility):
    #gets Presets.PresetID
    preset_id = preset[0]
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # updates visibility
    c.execute('''UPDATE Presets SET is_public = ? WHERE Preset_id = ? ''',(visibility,preset_id))
    db.commit()
    db.close()

#loads the preset into the control frame, top control frame, and preset control frame
def loadPreset(preset,manager_frame=None,preset_frame=None,top_frame=None):
    if manager_frame:
        # destroys all the existing ants and settings
        for ant,frame in manager_frame.ant_frames:
            frame.destroy()
        manager_frame.ant_frames = []
    
    # selects the configuration json from the preset
    config = preset[3]
    # json loads it
    data = json.loads(config)
    #extracts the values
    LA.canvas_size = data["canvasSize"]
    LA.cell_size = data["cellSize"]
    LA.delay = data["delay"]
    LA.colours = data["colours"]
    LA.ants = []
    LA.resetGrid()
    LA.firstDraw()
    # loops through each ant
    for ant in data["ants"]:
        # gets basic info
        start_pos = ant["startpos"]
        start_dir = ant["startdir"]
        raw_rules = ant["rules"]
        rules = []
        # parses and does the rules
        for rule in raw_rules:
            turn , new_colour = rule[0],rule[1]
            # puts it in a tuple
            parsed_rule = (int(turn), int(new_colour))
            rules.append(parsed_rule)
        # makes sure there are enough rules
        LA.ensureRulesLengthForAnt(rules)
        ant = LA.Ant(start_pos,start_dir,rules)
        # adds an ant to the manager
        LA.addAnt(ant)
        # makes the frame
        if manager_frame:
            manager_frame.addAntFrame(ant)
    if preset_frame:
        # updates ID label
        preset_frame.preset_ID_label["text"] = preset[0]
        #update name box
        preset_frame.name_entry.delete(0,END)
        preset_frame.name_entry.insert(0,preset[2])
        #updates the public checkbox
        preset_frame.public_var.set(preset[4])
    if top_frame:
        #updates top frame canvas size
        top_frame.canvas_var.set(LA.canvas_size)
        #updates top frame delay
        top_frame.delay_var.set(LA.delay)
        #updates top frame cell size
        top_frame.cell_var.set(LA.cell_size)

class PresetControllerFrame(Frame):
    def __init__(self, parent):
        # makes the frame
        super().__init__(parent, padx=6,pady=6)
        # preset menu label
        Label(self,text="Preset Menu").grid(row=0,column=0)
        # name entry
        self.name_entry = Entry(self)
        self.name_entry.grid(row=1,column=0,sticky="w")
        # public checkbox
        self.public_var = IntVar(value=0)
        Checkbutton(self,text="Public",variable=self.public_var).grid(row=1,column=1)
        # preset ID label
        self.preset_ID_label = Label(self,text="N/A")
        self.preset_ID_label.grid(row=0,column=1)
        #save button
        self.save_button = Button(self,text="save",command = self.save)
        self.save_button.grid(row=2,column=0)
        # update button
        self.update_button = Button(self,text = "update", command = self.update)
        self.update_button.grid(row=2,column=1)
    
    # save function for the save button. Will take the required fields from the frames and then save it to the sql database
    def save(self):
        # confirms if there is already a preset in the Presets table with the same settings.
        def checkConfig(settings,profile):
                db = sqlite3.connect("nea.db")
                c = db.cursor()
                c.execute('''SELECT * FROM Presets WHERE User_ID = ? AND config = ?''',(profile[0],settings))
                presets = c.fetchone()
                db.commit()
                db.close()
                if presets:
                    return True
                return False
        
        # confirms if there is already a preset in the Presets table with the same name.
        def checkName(name,profile):
            db = sqlite3.connect("nea.db")
            c = db.cursor()
            c.execute('''SELECT * FROM Presets WHERE User_ID = ? AND name = ?''',(profile[0],name))
            presets = c.fetchone()
            db.commit()
            db.close()
            if presets:
                return True
            return False
        
        # checks if there is a profile and doesnt allow the user to save if there is one
        if not LO.profile:
            messagebox.showerror("Error","Please sign in to save")
            return
        # gets the preset name
        preset_name = self.name_entry.get().strip()
        # if there is no name it will find out how many presets there are with untitled at the start then name the new one accordingly
        if len(preset_name)==0:
            db = sqlite3.connect("nea.db")
            c = db.cursor()
            c.execute('''SELECT * FROM Presets WHERE User_ID = ? AND name LIKE "Untitled%"''',(LO.profile[0],))
            presets = c.fetchall()
            db.commit()
            db.close()
            preset_name="Untitled "+str(len(presets)+1)
        
        # ensures the same name isnt used twice by a user
        name_exists = checkName(preset_name,profile)
        if name_exists:
            messagebox.showerror("Error","Name already in use by another preset")
            return
        #makes the json of the settings
        config = configJson()
        config_exists=checkConfig(config,profile)
        #checks if the settings are in use
        if config_exists:
            messagebox.showerror("Error","You already have these settings saved")
            return
        # gets the public checkbox
        is_public = bool(self.public_var.get())
        # saves it to the database
        self.savePreset(profile,config,preset_name,is_public)
        new_id = getPresetID(profile,config)
        self.preset_ID_label["text"] = new_id

        # saves the preset using sql
    def savePreset(self,profile,config,preset_name,is_public):
        #gets user id
        user_id = profile[0]
        #connects to DBMS
        db = sqlite3.connect("nea.db")
        #allows us to work with database
        c = db.cursor()
        # adds the preset
        c.execute('''INSERT INTO Presets (User_ID, name, config, is_public)
                VALUES (?,?,?,?)''',(user_id,preset_name,config,is_public))

        db.commit()
        db.close()
    
    def update(self):
        if LO.profile:
            # gets the old preset before updating
            preset_id = int(self.preset_ID_label["text"])
            old_preset = getPresetFull(preset_id)
            if LO.profile[0] != old_preset[1]:
                messagebox.showerror("Error","cannot edit this preset as its not yours")
                return None
            # changes the preset name if different
            new_preset_name = self.name_entry.get().strip()
            if new_preset_name != old_preset[2]:
                editPresetName(old_preset,new_preset_name)
            # changes the preset name if different
            new_config = configJson()
            if new_config != old_preset[3]:
                editPresetConfig(old_preset,new_config)
            # changes the preset name if different
            new_visibility = bool(self.public_var.get())
            if new_visibility!= old_preset[4]:
                editPresetVisiblity(old_preset,new_visibility)
        else:
            messagebox.showerror("Error","Please sign in to update")


if __name__ == "__main__":
    canvas_size = 600
    cell_size = 10
    delay = 1
    colours = ["#ffffff", "#000000"]
    ants = [LA.Ant("Center",0,[(1,1),(-1,0)]), LA.Ant("Top Left",1,[(1,0),(0,1)])]
    profile = (1, 'admin', 'Admin1', 'admin@autism.com')
    json_string = configJson()
    preset_name = "Preset 1"
    is_public = False
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # removes the preset
    c.execute('''SELECT * FROM Presets WHERE Preset_ID = 1''')
    result = c.fetchone()
    db.commit()
    db.close()
    loadPreset(result)