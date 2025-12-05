from tkinter import *
from tkinter import ttk
from tkinter import simpledialog, messagebox
import os
import datetime
import shutil

root = Tk()
root.title("File System")
pathLable1 = ttk.Label(root, text="path here ") # this displays what drive/storage device your currently looking at 
pathLable1.grid(row=0, column=0, pady=5)
pathBut2 = ttk.Button(root, text="Back", command = lambda: goBack()) # this is a button so we can navigate out of a folder using the goBack function
pathBut2.grid(row=0, column=0, sticky="w", padx=5, pady=5)
pathBut3 = ttk.Button(root, text="New Folder", command= lambda: makeNewFolder()) # a button to create a new folder
pathBut3.grid(row=0, column=0, sticky="w", padx= 85, pady=5)
pathBut4 = ttk.Button(root, text="New File", command= lambda: makeNewFile()) # a button to create a new file
pathBut4.grid(row=0, column=0, sticky="w", padx= 165, pady=5)

deleteBut = ttk.Button(root, text="Delete", command=lambda: deleteStuff())# this button will delete files or folders
deleteBut.grid(row=0,column=0, sticky="e", padx=5, pady=5)
renameBut = ttk.Button(root, text="Rename", command= lambda: renameStuff()) # this will rename files or folders
renameBut.grid(row=0, column=0, sticky="e", padx= 85, pady=5)
tree = ttk.Treeview(root, columns=("col1", "col2", "col3", "col4"),show ="headings")
tree.grid(row=1,column=0, sticky="nsew", padx= 5) #this is where we display our files and directories
tree.heading("col1", text="Names")
tree.heading("col2", text="Types")
tree.heading("col3", text="Size")
tree.heading("col4", text="Modified")
root.rowconfigure(1, weight=1)
root.columnconfigure(0, weight=1)

statusLable1 = ttk.Label(root, text="Status: Ready") # cupdates the user the stauts of what they are doing
statusLable1.grid(row=2, column=0,pady=5)
statusLable2 = ttk.Label(root, text="Items: 2")
statusLable2.grid(row=2, column=0, sticky="w", padx=5, pady=5)

def getDirectory(path):
    global thePath
    thePath = path
    pathLable1.config(text=f"Current path: {path}")
    for x in tree.get_children(): # this clears all the items in our current Directory by looping through 
        tree.delete(x)
    try:
       allItems = os.listdir(path) # this lists all the items in our current drive
    except FileNotFoundError:
        messagebox.showerror("An Error Ocuurred","Cannot find this path.")
        statusLable1.config(text=f"Error: Path '{path}' not found.")
        return
    except PermissionError:
        messagebox.showerror("An Error Ocuurred","You dont have premission for this path.")
        statusLable1.config(text=f"Error you do not have permission for '{path}'.")
        return
    numAllItems = len(allItems) # this get the number items that are in our drive
    statusLable2.config(text=f"Items: {numAllItems}")
    
    for y in allItems: # joins all the directories and files into one list 
        allPath = os.path.join(path, y)
        if os.path.isdir(allPath):
            fileType = "Directory"
            size = "-"
        else:
            fileType = "File"
            size = f"{os.path.getsize(allPath)} bytes"
        modTime = datetime.datetime.fromtimestamp(os.path.getmtime(allPath)).strftime("%Y-%m-%d %H:%M") # formates the time of the file or directory was modifed in Year, Month, Day, Hour, and Minute
        tree.insert("","end", values=(y, fileType, size, modTime))

    #statusLable1.config(text="Status: Directory has been Loaded")

def on_double_click(event): # allows us to navigate directories with a double click
    targetItem = tree.focus()
    if not targetItem:
        return
    values = tree.item(targetItem, "values")
    if not values:
        return
    name = values[0]
    fileType = values[1]
    wholePath = os.path.join(thePath, name)
    getDirectory(wholePath) if fileType == "Directory" else openFiles(wholePath, name) # this checkes if its a directory or a file 

def openFiles(pathOfFile, nameOfFile): # this will allow us to open .txt files to read and edit them 
    readPlane = Toplevel(root)
    readPlane.title(f"{nameOfFile}")
    readPlane.geometry("500x500")
    textFrame = ttk.Frame(readPlane)
    textFrame.pack(fill=BOTH, expand=True, padx=5, pady=5)
    
    t = Text(textFrame, wrap="word")
    t.pack(side=LEFT, fill=BOTH, expand=True)
    try:
        with open(pathOfFile, "r", encoding="utf-8", errors = "replace") as f:
            display = f.read()
        t.insert("1.0", display)
    except Exception as e:
        messagebox.showerror("Error",f"Cannot open file {e}")
        return
    
    def saveFile():
        editDisplay = t.get("1.0", END)
        try:
            with open(pathOfFile, "w", encoding = "utf-8", errors = "replace") as f:
                f.write(editDisplay)
            statusLable1.config(text=f"Saved changes to '{nameOfFile}'.") 
            getDirectory(thePath)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot save file {e}")
    saveBut = ttk.Button(readPlane, text="Save", command= saveFile)  
    saveBut.pack(side=LEFT, padx=5, pady=5)  
    closeBut = ttk.Button(readPlane, text="Close", command=readPlane.destroy)
    closeBut.pack(side=RIGHT, padx=5, pady=5)


def goBack(): # allows us to move back out of our folder
    global thePath
    originalFolder = os.path.dirname(thePath)
    if originalFolder == thePath or originalFolder == "":
        statusLable1.config(text ="At root directory.")
        return
    getDirectory(originalFolder)

def makeNewFolder(): # creates a new folder
    folderName = simpledialog.askstring("New Folder", "Enter folder name:", parent=root)
    if folderName is None: # when the user decides not to create a new folder
        statusLable1.config(text="New folder was not created")
        return
    folderName = folderName.strip() # this allows us to have consistencey when we enter text
    if folderName =="": # incase the user didnt put a name for the folder
        statusLable1.config(text="Folder must have a name")
        return
    
    pathOfNewFolder = os.path.join(thePath, folderName)
    try:
        os.mkdir(pathOfNewFolder)
        statusLable1.config(text= f"Folder: '{folderName}' was added.")
        getDirectory(thePath)
    except FileExistsError:
        messagebox.showerror("An Error Occurred", f"Folder '{folderName}' already exists.")
        statusLable1.config(text= f"Folder: '{folderName}' already exists.")
    except PermissionError:
        messagebox.showerror("An Error Ocuurred","Cannot create a folder here.")
        statusLable1.config(text= "premission denied")

def makeNewFile():
    fileName = simpledialog.askstring("New File", "Enter file name:", parent=root)
    if fileName is None: # when the user decides not to create a new file
        statusLable1.config(text="New file was not created")
        return
    fileName = fileName.strip() # this allows us to have consistencey when we enter text
    if fileName =="": # incase the user didnt put a name for the file
        statusLable1.config(text="File must have a name")
        return
    
    pathOfNewFile = os.path.join(thePath,fileName)
    try:
        with open(pathOfNewFile, "x") as f:
            pass
        statusLable1.config(text= f"File: '{fileName}' was added.")
        getDirectory(thePath)
    except FileExistsError:
        messagebox.showerror("An Error Occurred", f"File '{fileName}' already exists.")
        statusLable1.config(text= f"File: '{fileName}' already exists.")
    except PermissionError:
        messagebox.showerror("An Error Ocuurred","Cannot create a file here.")
        statusLable1.config(text= "premission denied.")

def deleteStuff():
    targetItem = tree.focus()
    if not targetItem:
        return
    values = tree.item(targetItem, "values")
    if not values:
        return
    name = values[0]
    fileType = values[1]
    wholePath = os.path.join(thePath, name)
    if fileType == "Directory":
        isDeleting = messagebox.askyesno("Deleting Folder", f"Do you want to delete the folder: '{name}' ?")
    else:
        isDeleting = messagebox.askyesno("Deleting File", f"Do you want to delete the file: '{name}' ?")
    if not isDeleting:
        statusLable1.config(text=f"Not deleting '{name}'.")
        return
    try:
        if fileType== "Directory":
            shutil.rmtree(wholePath)
        else: 
            os.remove(wholePath)
        statusLable1.config(text=f"'{name}' has been delted.")
        getDirectory(thePath)
    except FileNotFoundError:
        messagebox.showerror("An Error Occurred", f"File '{name}' does not exists.")
        statusLable1.config(text= f"File: '{name}' already exists.")
    except PermissionError:
        messagebox.showerror("An Error Ocuurred","Cannot create a folder here.")
        statusLable1.config(text= "premission denied.")

def renameStuff():
    targetItem = tree.focus()
    if not targetItem:
        return
    values = tree.item(targetItem, "values")
    if not values:
        return
    oldName = values[0]
    oldNamePath = os.path.join(thePath, oldName)
    newName = simpledialog.askstring("Rename", f"Enter an new name for '{oldName}'", parent=root)
    if newName is None: # when the user decides not to rename
        statusLable1.config(text="No new name was assigned")
        return
    newName = newName.strip()# this allows us to have consistencey when we enter text
    if newName == "":
        statusLable1.config(text="must make a new name.")
        return
    if newName == oldName:
        statusLable1.config(text="New name cannot be the same as old name.")
        return
    newNamePath = os.path.join(thePath, newName)
    try:
        os.rename(oldNamePath, newNamePath) # replacing the old path name wiht the new path name
        statusLable1.config(text=f"'{oldName}' was renamed to '{newName}'.")
        getDirectory(thePath)
    except FileExistsError:
        messagebox.showerror("An Error Occurred", f"'{newName}' already exists.")
        statusLable1.config(text= f"'{newName}' already exists.")
    except PermissionError:
        messagebox.showerror("An Error Ocuurred",f"Cannot rename '{oldName}'.")
        statusLable1.config(text= "premission denied.")

tree.bind("<Double-1>", on_double_click)   
thePath = os.path.expanduser("~")
getDirectory(thePath)
root.mainloop()
