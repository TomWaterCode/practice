from tkinter import *
from tkinter import ttk
from tkinter import messagebox
from presetcontrol import loadPreset
import sqlite3
import login as LO

def deletePreset(preset):
    preset_id = preset[0]
    db = sqlite3.connect("nea.db")
    #allows us to work with database
    c = db.cursor()
    # removes the preset
    c.execute('''DELETE FROM Presets WHERE Preset_ID = ?''',(preset_id,))
    db.commit()
    db.close()

# sets the globals for the other widgets by default
manager_frame = None
preset_menu = None
top_controls = None

# class to hold all ant settings frames
class PresetViewerFrame(Frame):
    def __init__(self, parent, manager_frame=None, preset_menu=None, top_controls=None):
        # makes the frame
        super().__init__(parent, padx=8,pady=8)
        self.parent = parent
        self.preset_frames = []
        self.manager_frame = manager_frame
        self.preset_menu = preset_menu
        self.top_controls = top_controls

        # ant settings label
        Label(self, text="Presets", font=(11)).grid(row=0,column=0)

        # Refresh Button
        Button(self,text="Refresh",command=self.updateResults).grid(row=0,column=5,sticky="e")

        # search by label
        Label(self, text="Search by:").grid(row=0,column=1,sticky="e")

        # search by options
        searchByOptions = [
            "Name", "Preset ID"
        ]
        self.chosenSearchBy = StringVar(value=searchByOptions[0])
        # makes a dropdown list to choose what to search by
        self.searchCombo = ttk.Combobox(self, values=searchByOptions, textvariable=self.chosenSearchBy, width = 8, state="readonly")
        self.searchCombo.grid(row=0,column=2,sticky="e")

        self.searchVar = StringVar()
        # Search Bar for either preset ID or name
        self.presetSearch = Entry(self, textvariable=self.searchVar)
        self.presetSearch.grid(row=0, column=3,sticky="e")

        # Sort By options
        sortByOptions = [
            "Name", "Preset ID"
        ]
        self.chosenSortBy = StringVar(value=sortByOptions[1])
        # makes a dropdown list to choose what to sort by
        self.sortCombo = ttk.Combobox(self, values=sortByOptions, textvariable=self.chosenSortBy, width = 8, state="readonly")
        self.sortCombo.grid(row=0,column=4,sticky="e")

        #67

        # adds tracers so I can live update
        self.searchVar.trace_add("write",self.updateResults)
        self.chosenSortBy.trace_add("write",self.updateResults)
        self.chosenSearchBy.trace_add("write",self.updateResults)

        # makes a canvas to store the frame as a frame cant be scrolled
        self.canvas = Canvas(self,width=1080, height=500)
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

        self.canvas.grid(row=1, column=0, columnspan=4)
        self.scrollbar.grid(row=1, column=5, sticky="ns")

        self.updateResults()


    def updateResults(self,*args):
        self.searchBy = self.chosenSearchBy.get()
        self.sortBy = self.chosenSortBy.get()
        self.query = self.searchVar.get()

        if self.query:
            if self.searchBy == "Name":
                results = self.nameSearch()
            
            elif self.searchBy == "Preset ID":
                results = self.IDSearch()        
        else:
            results = self.loadAll()
        
        self.loadResults(results)

    def nameSearch(self):
        # clears existing presets
        self.reset()
        db = sqlite3.connect("nea.db")
        #allows us to work with database
        c = db.cursor()
        # gets all presets and the users if logged
        self.query = f"{self.query}%"
        if LO.profile:
            user_id = LO.profile[0]
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE (is_public=1 OR User_ID=?) AND name LIKE ? ORDER BY name ASC''',(user_id,self.query))
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE (is_public=1 OR User_ID=?) AND name LIKE ? ORDER BY Preset_ID ASC''',(user_id,self.query))
        
        # otherwise it will just get all public presets
        else:
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 AND name LIKE ? ORDER BY name ASC''',(self.query,))
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 AND name LIKE ? ORDER BY Preset_ID ASC''',(self.query,))
        results = c.fetchall()
        db.commit()
        db.close()
        return results

    def IDSearch(self):
        # clears existing presets
        self.reset()
        db = sqlite3.connect("nea.db")
        #allows us to work with database
        c = db.cursor()
        # gets all presets and the users if logged
        self.query = f"{self.query}%"
        if LO.profile:
            user_id = LO.profile[0]
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE (is_public=1 OR User_ID=?) AND Preset_ID LIKE ? ORDER BY name ASC ''',(user_id,self.query))
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE (is_public=1 OR User_ID=?) AND Preset_ID LIKE ? ORDER BY Preset_ID ASC ''',(user_id,self.query))

        # otherwise it will just get all public presets
        else:
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 AND Preset_ID LIKE ? ORDER BY name ASC''',(self.query,))
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 AND Preset_ID LIKE ? ORDER BY Preset_ID ASC''',(self.query,))
        results = c.fetchall()
        db.commit()
        db.close()

        return results
    
    def loadAll(self):
        print(self.sortBy)
        # clears existing presets
        self.reset()
        db = sqlite3.connect("nea.db")
        #allows us to work with database
        c = db.cursor()
        # gets all presets and the users if logged
        if LO.profile:
            user_id = LO.profile[0]
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 OR User_ID=? ORDER BY name ASC''',(user_id,))
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 OR User_ID=? ORDER BY Preset_ID ASC''',(user_id,))
        
        # otherwise it will just get all public presets
        else:
            # gets all presets
            if self.sortBy == "Name":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 ORDER BY name ASC''')
            elif self.sortBy == "Preset ID":
                c.execute('''SELECT * FROM Presets WHERE is_public=1 ORDER BY Preset_ID ASC''')
        results = c.fetchall()
        db.commit()
        db.close()

        return results
    
    def loadResults(self,results):
        coli = 0
        rowi = 0
        # goes through the presets and makes frames for each one
        for preset in results:
            presetframe = PresetFrame(self.container,preset,self.manager_frame,self.preset_menu,self.top_controls)
            presetframe.grid(row=rowi,column=coli)
            coli += 1
            if coli>=9:
                coli = 0
                rowi += 1
            self.preset_frames.append(presetframe)
        
    
    def reset(self):
        # destroys all preset frames
        for widget in self.container.grid_slaves():
            widget.destroy()
        # clears array
        self.preset_frames.clear()
        # resets scroll wheel
        self.canvas.configure(scrollregion=(0, 0, 0, 0))


# class to hold all ant settings frames
class PresetFrame(Frame):
    def __init__(self, parent, preset, manager_frame=None, preset_menu=None, top_controls=None):
        # makes the frame
        super().__init__(parent, padx=8,pady=8, relief="ridge", borderwidth=2)
        self.parent = parent
        self.preset = preset
        # extracts the wanted data from the preset list
        self.presetID = preset[0]
        self.name = preset[2]
        self.visibility=preset[4]

        self.manager_frame = manager_frame
        self.preset_menu = preset_menu
        self.top_controls = top_controls

        # name label
        Label(self, text=f"Name : {self.name}").grid(row=0,column=0)
        # preset ID
        Label(self, text=f"Preset ID : {self.presetID}").grid(row=1,column=0)
        # visiblity label
        if self.visibility == 0:
            self.visibility = "Private"
        elif self.visibility == 1:
            self.visibility = "Public"
        
        Label(self, text=f"Visibility : {self.visibility}").grid(row=2,column=0)
        
        # Load button
        Button(self, text="Load",command=self.load).grid(row=3,column=0)
        # Edit button
        Button(self,text="Delete",command=self.delete).grid(row=4)

    def load(self):
        loadPreset(self.preset,self.manager_frame,self.preset_menu,self.top_controls)
    
    def delete(self):
        if LO.profile:
            if LO.profile[0] == self.preset[1]:
                parent = self.winfo_toplevel()
                confirmWindow = Toplevel(parent)
                confirmWindow.title("Confirm Delete")
                confirmWindow.grab_set()

                Label(confirmWindow,text="Are you sure you want to delete?").grid(row=0,column=0,columnspan=2)

                def popup_destroy():
                    confirmWindow.grab_release()
                    confirmWindow.destroy()
                
                def yesButton():
                    deletePreset(self.preset)
                    popup_destroy()
                
                Button(confirmWindow,text="Yes",command=yesButton).grid(row=1,column=1)
                Button(confirmWindow,text="No",command=popup_destroy).grid(row=1,column=0)

                # when window is closed by user it gives control back to the root.
                confirmWindow.protocol("WM_DELETE_WINDOW", popup_destroy)

            else:
                messagebox.showerror("Error","This isnt your preset to delete")



if __name__ == "__main__":
    profile = (1, 'admin', 'Admin1', 'admin@autism.com')
    window = Tk()
    preset_viewer_frame = PresetViewerFrame(window,profile)
    preset_viewer_frame.pack()
    window.mainloop()