import pygame
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import os

class Queue():
    def __init__(self):
        self.queue=[]
        self.front=0
        self.rear=-1

    # checks if its empty
    def isEmpty(self):
        return self.front>self.rear

    # adds an item to the queue and indexes the rear
    def addItem(self,item):
        self.rear += 1
        self.queue.append(item)

    # removes an item
    def removeItem(self):
        if self.isEmpty():
            return True
        else:
            item = self.queue[self.front]
            self.queue.pop(self.front)
            self.rear -= 1
            return item

class AudioPlayerFrame(Frame):
    def __init__(self, parent):
        # makes the frame
        super().__init__(parent, padx=6,pady=6)
        #starts pygame to play music
        pygame.init()

        self.queue=None
        #Label for song
        Label(self, text="Song:").grid(row=0,column=0)
        # gets all choices to play a song
        self.directory,self.song_options = self.findFiles()
        self.chosen_song= StringVar(value=self.song_options[0])
        # combobox for songs
        self.song_combo = ttk.Combobox(self, values=self.song_options, textvariable=self.chosen_song, width=15, state="readonly")
        self.song_combo.grid(row=0,column=1)
        # start button
        Button(self, text="Start",command=self.start).grid(row=0,column=2)
        # pause and play button
        self.pause_button = Button(self, text="Pause",command=self.pause)
        self.pause_button.grid(row=0,column=3)
        # variable to track if the user wants to loop
        self.repeat_var = IntVar(value=0)
        # check button to allow the user to loop
        Checkbutton(self,text="Loop", variable=self.repeat_var,command=self.removeShuffle).grid(row=0,column=4)
        # variable to track if the user wants the songs shuffled
        self.shuffle_var = IntVar(value=0)
        # checkbox to allow the user to shuffle songs
        Checkbutton(self,text="Shuffle", variable=self.shuffle_var,command=self.removeLoop).grid(row=0,column=5)

    
    def findFiles(self):
        audio_files=[]
        directory=os.path.dirname(os.path.abspath(__file__))
        all_files = os.listdir(directory)
        for file in all_files:
            split_file = file.split(".")
            try:
                if split_file[1] in ["mp3","wav"]:
                    audio_files.append(file)
            except IndexError: pass
        return directory,audio_files

    def start(self,callback=None):
        if not self.queue:
            repeat=self.repeat_var.get()
            self.shuffle(repeat)
        self.current_song=self.chosen_song.get()
        pygame.mixer.music.load(self.directory+"\\"+self.current_song)
        pygame.mixer.music.play()
        self.isSongOver()
    
    def pause(self):
        try:
            if self.pause_button["text"]=="Pause":
                self.pause_button["text"]="Play"
                pygame.mixer.music.pause()
            elif self.pause_button["text"]=="Play":
                self.pause_button["text"]="Pause"
                pygame.mixer.music.unpause()
        except pygame.error: messagebox.showerror("Error","Press Start First")
    
    def isSongOver(self):
        # if its busy it will wait another 500ms
        if pygame.mixer.music.get_busy():
            self.after(500,self.isSongOver)
        else:
            # checks if the repeat box is ticked
            repeat = self.repeat_var.get()
            if repeat==1 and self.queue==None:
                self.chosen_song.set(self.current_song)
                self.start(callback=True)
            elif self.queue:
                if not self.queue.isEmpty():
                    self.chosen_song.set(self.queue.removeItem())
                    self.start(callback=True)
    
    def shuffle(self,repeat):
        self.queue=None
        used_indexes=[]
        # if the user wants it shuffled
        if self.shuffle_var.get()==1:
            self.queue=Queue()
            import random
            # loads up the queue
            #ensures the correct number of songs entered
            for i in range (0,len(self.song_options)):
                #randomly selects an index
                random_index=random.randint(0,(len(self.song_options)-1))
                # if it is already in the queue it will reroll
                while random_index in used_indexes:
                    random_index=random.randint(0,(len(self.song_options)-1))
                used_indexes.append(random_index)
                self.queue.addItem(self.song_options[random_index])
        else:
            self.queue=None

    def removeShuffle(self):
        loop = self.repeat_var.get()
        if loop == 1:
            self.shuffle_var.set(0)
    
    def removeLoop(self):
        shuffle = self.shuffle_var.get()
        if shuffle == 1:
            self.repeat_var.set(0)



if __name__ == "__main__":
    window = Tk()
    Audio = AudioPlayerFrame(window)
    Audio.grid(row=1,column=1)
    window.mainloop()
