import ttkbootstrap as tb
import tkinter as tk
from tkinter import *
from tkinter import ttk, filedialog, messagebox
import cv2 as cv
from PIL import Image, ImageTk
from database import *
from tkcalendar import DateEntry
from datetime import date
import os 
from io import BytesIO
from ttkbootstrap.constants import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# Initialize camera variable and a flag to control the video feed 
cap = None

# This will indicate if the camera is running 
running = False

global notebook1
global camera_tab
global lbl_video

# Function to close the specified tab
def close_tab(tab_frame):
    tab_index = notebook.index(tab_frame)  # Get the index of the tab
    notebook.forget(tab_index)             # Remove the tab from the notebook

# Function to update the video feed in the window
def update_frame():
    global cap, running
    # Stop updating the frame if the camera is stopped
    if not running:
        return  

    # Reinitialize the camera if it's not opened yet or closed
    if cap is None or not cap.isOpened():
        cap = cv.VideoCapture(0)
        cap.set(3, 1080)  # Set width
        cap.set(4, 840)  # Set height
    
    # Capture frame-by-frame from the camera
    success, img = cap.read()  

    if success:
        # Convert the frame to RGB (from BGR used by OpenCV)
        frame = cv.cvtColor(img, cv.COLOR_BGR2RGB)

        # Convert the image to a format tkinter can use
        img_pil = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img_pil)

        # Update the tkinter label with the new frame
        lbl_video.imgtk = imgtk
        lbl_video.configure(image=imgtk)
        lbl_video.lift()  # Bring lbl_video to the front during updates

    # Schedule the next frame update
    # Continue only if running is True
    if running:
        lbl_video.after(1, update_frame) 

# Function to close all open tabs in the notebook
def close_all_tabs():
    global notebook
    if 'notebook' in globals() and notebook.winfo_exists():  # Check if the notebook exists
        # Forget all tabs
        for tab in notebook.tabs():
            notebook.forget(tab)
        # Destroy the notebook itself to remove it entirely
        notebook.destroy()  # This removes the notebook widget entirely

# Function to close all open tabs in the notebook
def close_camera_tab():
    if 'notebook1' in globals() and notebook1.winfo_exists():  # Check if the notebook exists
        # Forget all tabs
        for tab in notebook1.tabs():
            notebook1.forget(tab)
        # Destroy the notebook itself to remove it entirely
        notebook1.destroy()  # This removes the notebook widget entirely

# Function to start the camera feed
def start_camera():
    #close_all_tabs()  # Close all tabs
    #stop_camera()     # Stop any previously running camera feed
    global running
    running = True    # Set the running flag to True
    lbl_video.lift()  # Bring the video label to the front
    update_frame()    # Start updating the video feed
 
# Function to stop the camera feed
def stop_camera():
    global cap, running
    running = False  # Stop updating the frames

    # Release the camera
    if cap is not None and cap.isOpened():
        cap.release()

    # Clear the video label
    if lbl_video.winfo_exists():
        lbl_video.config(image='')


# Function to open a file dialog to select an image
def upload_image():
    file_path = filedialog.askopenfilename(filetypes=[("Image files", ".jpg;.jpeg;*.png")])
    if file_path:
        img_label.config(text=file_path)  # Display the image path

# Function to validate the selected date
def validate_date(event=None):
    selected_date = birth_date_entry.entry.get()
    today = date.today()

    # Parse the selected date into a datetime object
    try:
        selected_date_obj = date.fromisoformat(selected_date)
    except ValueError:
        messagebox.showerror("Invalid Date", "Please enter a valid date in the format YYYY-MM-DD.")
        birth_date_entry.entry.delete(0, 'end')
        birth_date_entry.entry.insert(0, today.isoformat())
        return

    # Check if the selected date is in the future
    if selected_date_obj > today:
        messagebox.showerror("Invalid Date", "You cannot select a future date!")
        # Resetting to today's date if a future date is selected
        birth_date_entry.entry.delete(0, 'end')
        birth_date_entry.entry.insert(0, today.isoformat())

# Function to validate that only numbers are entered
def validate_numeric_input(action, value):
    if action == '1':  # '1' means an insert action (0 means delete)
        return value.isdigit()  # Allow only if the inserted value is numeric
    return True

# Function to validate that only alphabetic characters are entered
def validate_alpha_input(action, value):
    if action == '1':  # '1' means an insert action (0 means delete)
        return value.isalpha() or value.isspace()  # Allow only alphabetic characters and spaces
    return True

global tree 

def show_image(event, image_data_map):
    selected_item = tree.selection()  # Get the selected item
    if selected_item:
        item_data = tree.item(selected_item)['values']
        criminal_id = item_data[0]  # The first value is the ID
        binary_image_data = image_data_map.get(criminal_id)  # Retrieve the image data using the ID

        if isinstance(binary_image_data, bytes):  # Ensure the image data is in bytes
            try:
                # Convert binary data to image
                image_stream = BytesIO(binary_image_data)
                img = Image.open(image_stream)

                # Resize the image to fit the label
                img = img.resize((180, 100))
                img_tk = ImageTk.PhotoImage(img)

                # Display the image
                img_label.config(image=img_tk)
                img_label.image = img_tk  # Keep a reference to avoid garbage collection

                #print("Image displayed successfully.")
            except Exception as e:
                img_label.config(text="Error displaying image", image='')
                print(f"Error loading image: {e}")
        else:
            print("The image data is not in a valid bytes format.")

def start_camera_tab():
    close_all_tabs()
    stop_camera()


    notebook1.place(x=10, y=90, width=1870, height=920)


    notebook1.add(camera_tab, text="Camera Detection")


    lbl_video.place(x=940, y=70, height=540, width=1080)

    start_button = tb.Button(camera_tab, text=" Start ", bootstyle='darkly', command=start_camera)
    start_button.place(x=1360, y=810, width=150, height=60)

    stop_button = tb.Button(camera_tab, text=" stop ", bootstyle='darkly', command=stop_camera)
    stop_button.place(x=1530, y=810, width=150, height=60)

    # Close Tab button
    close_button = tb.Button(camera_tab, text=" Close Tab ", bootstyle='darkly', command= close_camera_tab)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook1.lift()


def create_crime_type_pie_chart(parent, x, y):
    data = get_crimes_by_type()
    if data:
        crime_types = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')  # Dark background
        ax.set_facecolor('#343a40')         # Dark background

        ax.pie(counts, labels=crime_types, autopct='%1.1f%%', startangle=90,
               textprops={'fontsize': 6, 'color': 'white'})
        ax.axis('equal')
        ax.set_title('Crimes by Type', fontsize=8, color='white')

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No crime data available", foreground='white').place(x=x, y=y)

def create_crime_trends_line_chart(parent, x, y):
    data = get_crime_trends()
    if data:
        months = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.plot(months, counts, marker='o', linewidth=1, color='cyan')
        ax.set_xlabel('Month', fontsize=6, color='white')
        ax.set_ylabel('Number of Crimes', fontsize=6, color='white')
        ax.set_title('Crime Trends Over Time', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white', rotation=45)
        ax.tick_params(axis='y', labelsize=6, colors='white')

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No crime trend data available", foreground='white').place(x=x, y=y)

def create_nationality_bar_chart(parent, x, y):
    data = get_criminals_by_nationality()
    if data:
        nationalities = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.bar(nationalities, counts, color='skyblue')
        ax.set_xlabel('Nationality', fontsize=6, color='white')
        ax.set_ylabel('Number of Criminals', fontsize=6, color='white')
        ax.set_title('Criminals by Nationality', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white', rotation=45)
        ax.tick_params(axis='y', labelsize=6, colors='white')

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No nationality data available", foreground='white').place(x=x, y=y)

def create_gender_distribution_chart(parent, x, y):
    data = get_gender_distribution()
    if data:
        genders = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        wedges, texts, autotexts = ax.pie(
            counts,
            labels=genders,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 6, 'color': 'white'}
        )
        centre_circle = plt.Circle((0, 0), 0.70, fc='#343a40')
        fig.gca().add_artist(centre_circle)
        ax.axis('equal')
        ax.set_title('Gender Distribution', fontsize=8, color='white')

        for text in texts:
            text.set_color('white')

        for autotext in autotexts:
            autotext.set_color('white')

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No gender data available", foreground='white').place(x=x, y=y)

def create_age_distribution_histogram(parent, x, y):
    ages = get_criminal_ages()
    if ages:
        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.hist(ages, bins=range(min(ages), max(ages) + 5, 5), color='green', edgecolor='black')
        ax.set_xlabel('Age', fontsize=6, color='white')
        ax.set_ylabel('Number of Criminals', fontsize=6, color='white')
        ax.set_title('Age Distribution', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white')
        ax.tick_params(axis='y', labelsize=6, colors='white')

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No age data available", foreground='white').place(x=x, y=y)

def create_crimes_by_security_zone_chart(parent, x, y):
    data = get_crimes_by_security_zone()
    if data:
        zones = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.bar(zones, counts, color='orange')
        ax.set_xlabel('Security Zone', fontsize=6, color='white')
        ax.set_ylabel('Number of Crimes', fontsize=6, color='white')
        ax.set_title('Crimes by Security Zone', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white', rotation=45)
        ax.tick_params(axis='y', labelsize=6, colors='white')

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No security zone data available", foreground='white').place(x=x, y=y)

def create_common_crime_locations_chart(parent, x, y):
    data = get_common_crime_locations()
    if data:
        locations = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.barh(locations, counts, color='purple')
        ax.set_xlabel('Number of Crimes', fontsize=6, color='white')
        ax.set_ylabel('Location', fontsize=6, color='white')
        ax.set_title('Top Crime Locations', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white')
        ax.tick_params(axis='y', labelsize=6, colors='white')
        plt.gca().invert_yaxis()

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No location data available", foreground='white').place(x=x, y=y)

def create_criminal_associations_chart(parent, x, y):
    data = get_criminal_associations()
    if data:
        groups = [row_data[0] for row_data in data]
        counts = [row_data[1] for row_data in data]

        fig, ax = plt.subplots(figsize=(2.7, 2.7))
        fig.patch.set_facecolor('#343a40')
        ax.set_facecolor('#343a40')
        ax.bar(groups, counts, color='red')
        ax.set_xlabel('Criminal Group', fontsize=6, color='white')
        ax.set_ylabel('Number of Members', fontsize=6, color='white')
        ax.set_title('Criminal Associations', fontsize=8, color='white')
        ax.tick_params(axis='x', labelsize=6, colors='white', rotation=45)
        ax.tick_params(axis='y', labelsize=6, colors='white')

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        # Use place instead of grid
        canvas.get_tk_widget().place(x=x, y=y)
    else:
        ttk.Label(parent, text="No association data available", foreground='white').place(x=x, y=y)

def show_database_tab():
    close_all_tabs()
    stop_camera()

    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    show_db_tab = Frame(notebook, bg="white")
    notebook.add(show_db_tab, text="Database")


    def show_criminals():
        columns = ("ID", "Full Name", "Date of Birth", "Age", "Gender", "Nationality", "Identification Number", "Last Known Address")

        global tree  # Making tree global so it can be accessed in the image displaying function

        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        # Define headings and configure columns
        for col in columns:
            tree.heading(col, text=col)
            if col == "ID":
                tree.column(col, width=20, anchor='center')
            elif col == "Full Name":
                tree.column(col, width=150, anchor='center')
            elif col == "Date of Birth":
                tree.column(col, width=120, anchor='center')
            elif col == "Age":
                tree.column(col, width=50, anchor='center')
            elif col == "Gender":
                tree.column(col, width=100, anchor='center')
            elif col == "Nationality":
                tree.column(col, width=120, anchor='center')
            elif col == "Identification Number":
                tree.column(col, width=180, anchor='center')
            elif col == "Last Known Address":
                tree.column(col, width=200, anchor='center')

            

        # Add a style to make headings more distinct
        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")

        # Add a vertical scrollbar to the Treeview
        scrollbar = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)

        data, image_data_map = fetch_all_criminals()

        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

            # Create a label to display the image when a row is selected
        global img_label
        img_label = tk.Label(show_db_tab, text="Select a row to view image", font=('Arial', 14))
        img_label.place(x=900, y=770)

        # Bind the Treeview selection to the show_image function, passing the image_data_map
        tree.bind('<<TreeviewSelect>>', lambda event: show_image(event, image_data_map))

    def show_criminal_records():
        columns = ("ID", "Crime Type", "Date of Crime", "Crime Location", "Security Zone", "Conviction Status", "Sentence Duration", "Bail Amount", "Case Number", "Criminal ID")

        global tree  # Making tree global so it can be accessed in the image displaying function

        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        # Define headings and configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')
            if col == "ID":
                tree.column(col, width=60, anchor='center')


        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")

        # Add a vertical scrollbar to the Treeview
        scrollbar = tb.Scrollbar(tree, orient=tk.HORIZONTAL, command=tree.xview, bootstyle='round')
        tree.configure(xscroll=scrollbar.set)
        scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)

        data = fetch_all_criminal_record()
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

    def show_case_details():
        columns = ("ID", "Case Number", "Court Name", "Sentence Duration", "Apeal Status", "Criminal ID")

        global tree  # Making tree global so it can be accessed in the image displaying function

        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")

        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)

        data = fetch_all_case_details()
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

    def show_contact_info():
        columns = ("ID", "Phone Number", "Email Address", "FaceBook ID", "Current Address", "Previous Address", "Criminal ID")

        global tree
        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")

        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)

        data = fetch_all_contact_information()
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

    def show_association_info():
        columns = ("ID", "Known Associate", "Criminal Group", "Criminal ID")
        global tree
        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")

        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)

        data = fetch_all_association_info()
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

    def show_health_report():
        columns = ("ID", "Date of Report", "Medical Condition", "Mental Health", "Physical Injury", "Medication", "Doctor Name", "Hospital Name", "Criminal ID")
        global tree
        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')

        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")
        
        # Add a vertical scrollbar to the Treeview
        scrollbar = tb.Scrollbar(tree, orient=tk.HORIZONTAL, command=tree.xview, bootstyle='round')
        tree.configure(xscroll=scrollbar.set)
        scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)    

        data = fetch_all_health_report()
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")

    def show_guarantor_info():
        columns = ("ID", "Full Name", "Relation to Criminal", "Contact Number", "Email Address", "Home Address", "Identification Number", "Occupation", "Paperwork Details", "Criminal ID")
        global tree
        # Create a Treeview widget to display the data
        tree = tb.Treeview(show_db_tab, columns=columns, show='headings', height=20)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor='center')
            if col == "Relation to Criminal":
                tree.column(col, width=250, anchor='center')


        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), padding=[10, 5], background="gray14")
        
        # Add a vertical scrollbar to the Treeview
        scrollbar = tb.Scrollbar(tree, orient=tk.HORIZONTAL, command=tree.xview, bootstyle='round')
        tree.configure(xscroll=scrollbar.set)
        scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        scrollbar1 = tb.Scrollbar(tree, orient=tk.VERTICAL, command=tree.yview, bootstyle='round')
        tree.configure(yscroll=scrollbar1.set)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        # Pack the Treeview widget
        tree.place(x=290, y=70, width=1530, height=680)  

        data, image_data_map = fetch_all_guarantors() 
        if data:
            for row in data:
                tree.insert('', tk.END, values=row)
        else:
            messagebox.showinfo("Info", "No data found in the database")
        
        global img_label
        img_label = tk.Label(show_db_tab, text="Select a row to view image", font=('Arial', 14))
        img_label.place(x=900, y=770)

        # Bind the Treeview selection to the show_image function, passing the image_data_map
        tree.bind('<<TreeviewSelect>>', lambda event: show_image(event, image_data_map))

    canvas = tb.Canvas(show_db_tab, width=10, height=720, highlightthickness=0)
    canvas.place(x=270, y=50)

    canvas.create_line(3, 0, 3, 750, fill='white', width=3)

    show_criminals_button = tb.Button(show_db_tab, text="Show Criminals", bootstyle='darkly', command=show_criminals)
    show_criminals_button.place(x=20, y=110, width=230, height=60)

    show_criminal_records_button = tb.Button(show_db_tab, text="Show Criminal Record", bootstyle='darkly', command=show_criminal_records)
    show_criminal_records_button.place(x=20, y=185, width=230, height=60)

    show_case_details_button = tb.Button(show_db_tab, text="Show Case Details", bootstyle='darkly', command=show_case_details)
    show_case_details_button.place(x=20, y=260, width=230, height=60)

    show_biometric_data_button = tb.Button(show_db_tab, text="Show Biometric Data", bootstyle='darkly', command=exit)
    show_biometric_data_button.place(x=20, y=335, width=230, height=60)

    show_contact_info_button = tb.Button(show_db_tab, text="Show Contact Info", bootstyle='darkly', command=show_contact_info)
    show_contact_info_button.place(x=20, y=410, width=230, height=60)

    show_association_info_button = tb.Button(show_db_tab, text="Show Association Info", bootstyle='darkly', command=show_association_info)
    show_association_info_button.place(x=20, y=485, width=230, height=60)

    show_health_report_button = tb.Button(show_db_tab, text="Show Health Report", bootstyle='darkly', command=show_health_report)
    show_health_report_button.place(x=20, y=560, width=230, height=60)

    show_guarantor_report_button = tb.Button(show_db_tab, text="Show Guarantor Report", bootstyle='darkly', command=show_guarantor_info)
    show_guarantor_report_button.place(x=20, y=635, width=230, height=60)

    # Close Tab button
    close_button = tb.Button(show_db_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1680, y=817, width=150, height=60)

    notebook.lift() # Ensures the notebook tab appears in front of other widgets

def add_guarantor_info():
    GuarantorFullName = full_name_entry.get()
    RelationshipToCriminal = relationship_to_criminal_entry.get()
    GuarantorContactNumber = contact_number_entry.get()
    GuarantorEmail = email_address_entry.get()
    GuarantorAddress = home_address_entry.get()
    IdentificationNumber = identification_number_entry.get()
    GuarantorOccupation = occupation_entry.get()
    PaperworkDetails = paperwork_details_entry.get()
    CriminalID = criminal_ID_entry.get()
    image_path = img_label.cget("text")

    if GuarantorFullName and RelationshipToCriminal and GuarantorContactNumber and GuarantorEmail and GuarantorAddress and IdentificationNumber and GuarantorOccupation and PaperworkDetails and CriminalID and image_path:
        insert_guarantor(GuarantorFullName, RelationshipToCriminal, GuarantorContactNumber, GuarantorEmail, GuarantorAddress, IdentificationNumber, GuarantorOccupation, PaperworkDetails, CriminalID, image_path)
        messagebox.showinfo("Success", "Criminal Record data has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")

def add_guarantor_info_tab():
    close_all_tabs()
    stop_camera()
    
    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addGuarantorInfo_tab = Frame(notebook, bg="white")
    notebook.add(addGuarantorInfo_tab, text="Add Guarantor Info")

    # Register the validation function
    validate_name_cmd = addGuarantorInfo_tab.register(validate_alpha_input)

    validate_cmd = addGuarantorInfo_tab.register(validate_numeric_input)

    tb.Label(addGuarantorInfo_tab, text="Full Name:", font=('Comic Sans', 14),).place(x=70, y=25)
    global full_name_entry
    full_name_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    full_name_entry.place(x=420, y=20)

    tb.Label(addGuarantorInfo_tab, text="Relationship TO Criminal:",  font=('Comic Sans', 14)).place(x=70, y=85)
    global relationship_to_criminal_entry
    relationship_to_criminal_entry =  tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    relationship_to_criminal_entry.place(x=420, y=80)

    tb.Label(addGuarantorInfo_tab, text="Contact Nuumber:", font=('Comic Sans', 14)).place(x=70, y=145)
    global contact_number_entry
    contact_number_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    contact_number_entry.place(x=420, y=140)

    tb.Label(addGuarantorInfo_tab, text="Email Address:", font=('Comic Sans', 14)).place(x=70, y=205)
    global email_address_entry
    email_address_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14))
    email_address_entry.place(x=420, y=200)

    tb.Label(addGuarantorInfo_tab, text="Home Address:", font=('Comic Sans', 14)).place(x=70, y=265)
    global home_address_entry
    home_address_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14))
    home_address_entry.place(x=420, y=260)

    tb.Label(addGuarantorInfo_tab, text="Identification Number:", font=('Comic Sans', 14)).place(x=70, y=330)
    global identification_number_entry
    identification_number_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14))
    identification_number_entry.place(x=420, y=325)

    tb.Label(addGuarantorInfo_tab, text="Occupation:", font=('Comic Sans', 14)).place(x=70, y=395)
    global occupation_entry
    occupation_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    occupation_entry.place(x=420, y=390)

    tb.Label(addGuarantorInfo_tab, text="Paperwork Details:", font=('Comic Sans', 14)).place(x=70, y=463)
    global paperwork_details_entry
    paperwork_details_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    paperwork_details_entry.place(x=420, y=455)

    tb.Label(addGuarantorInfo_tab, text="Upload Paperwork File:", font=('Comic Sans', 14)).place(x=70, y=520)
    global img_label
    img_label = tb.Label(addGuarantorInfo_tab, text="No file selected", font=('Comic Sans', 14))
    img_label.place(x=700, y=520)

    img_button = tb.Button(addGuarantorInfo_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=420, y=520, width=200, height=50)

    tb.Label(addGuarantorInfo_tab, text="Criminal ID:", font=('Comic Sans', 14)).place(x=70, y=585)
    global criminal_ID_entry
    criminal_ID_entry = tb.Entry(addGuarantorInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminal_ID_entry.place(x=420, y=585)

    # Submit button
    submit_button = tb.Button(addGuarantorInfo_tab, text=" Add ", bootstyle='darkly', command=add_guarantor_info)
    submit_button.place(x=1530, y=810, width=150, height=60)

    # Close Tab button
    close_button = tb.Button(addGuarantorInfo_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()


def add_criminal_record():
    CrimeType = crime_type_entry.get()
    DateOfCrime = crime_date_entry.entry.get()
    CrimeLocation = crime_location_entry.get()
    SecurityZone = security_zone_entry.get()
    ConvictionStatus = conviction_status_entry.get()
    SentenceDuration = sentence_duration_entry.get()
    BailAmount = bail_amount_entry.get()
    CaseNumber = case_number_entry.get()
    CriminalID = criminal_ID_entry.get()

    #print(f"{CrimeType}, {DateOfCrime}, {CrimeLocation}, {SecurityZone}, {ConvictionStatus}, {SentenceDuration}, {BailAmount}, {CaseNumber}, {CriminalID}")

    if CrimeType and DateOfCrime and CrimeLocation and SecurityZone and ConvictionStatus and SentenceDuration and BailAmount and CaseNumber and CriminalID:
        insert_criminal_record(CrimeType, DateOfCrime, CrimeLocation, SecurityZone, ConvictionStatus, SentenceDuration, BailAmount, CaseNumber, CriminalID)
        messagebox.showinfo("Success", "Criminal Record data has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")


def add_criminal_record_tab():
    close_all_tabs()
    stop_camera()
    
    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addCriminalRecord_tab = Frame(notebook, bg="white")
    notebook.add(addCriminalRecord_tab, text="Add Criminal Record")

    # Register the validation function
    validate_name_cmd = addCriminalRecord_tab.register(validate_alpha_input)

    validate_cmd = addCriminalRecord_tab.register(validate_numeric_input)

    tb.Label(addCriminalRecord_tab, text="Crime Type:", font=('Comic Sans', 14),).place(x=70, y=25)
    global crime_type_entry
    crime_type_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    crime_type_entry.place(x=360, y=20)

    tb.Label(addCriminalRecord_tab, text="Date of Crime:",  font=('Comic Sans', 14)).place(x=70, y=85)
    global crime_date_entry
    crime_date_entry =  tb.DateEntry(addCriminalRecord_tab, bootstyle="dark", dateformat='%Y-%m-%d')
    crime_date_entry.place(x=360, y=80)

    # Bind the validation function to the event when the date is selected and when the focus is lost
    #crime_date_entry.bind("<<DateEntrySelected>>", validate_date)
    #crime_date_entry.bind("<FocusOut>", validate_date)

    tb.Label(addCriminalRecord_tab, text="Crime Location:", font=('Comic Sans', 14)).place(x=70, y=145)
    global crime_location_entry
    # Register the validation function
    
    crime_location_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14),validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    crime_location_entry.place(x=360, y=140)

    tb.Label(addCriminalRecord_tab, text="Security Zone:", font=('Comic Sans', 14)).place(x=70, y=205)
    global security_zone_entry
    security_zone_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14))
    security_zone_entry.place(x=360, y=200)

    tb.Label(addCriminalRecord_tab, text="Conviction Status:", font=('Comic Sans', 14)).place(x=70, y=265)
    global conviction_status_entry
    conviction_status_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    conviction_status_entry.place(x=360, y=260)

    tb.Label(addCriminalRecord_tab, text="Sentence Duration:", font=('Comic Sans', 14)).place(x=70, y=330)
    global sentence_duration_entry
    sentence_duration_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14))
    sentence_duration_entry.place(x=360, y=325)

    tb.Label(addCriminalRecord_tab, text="Bail Amount:", font=('Comic Sans', 14)).place(x=70, y=395)
    global bail_amount_entry
    bail_amount_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    bail_amount_entry.place(x=360, y=390)

    tb.Label(addCriminalRecord_tab, text="Case Number:", font=('Comic Sans', 14)).place(x=70, y=463)
    global case_number_entry
    case_number_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    case_number_entry.place(x=360, y=455)

    tb.Label(addCriminalRecord_tab, text="Criminal ID:", font=('Comic Sans', 14)).place(x=70, y=530)
    global criminal_ID_entry
    criminal_ID_entry = tb.Entry(addCriminalRecord_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminal_ID_entry.place(x=360, y=520)

    # Submit button
    submit_button = tb.Button(addCriminalRecord_tab, text="Add Record", bootstyle='darkly', command=add_criminal_record)
    submit_button.place(x=1530, y=810, width=150, height=60)

    # Close Tab button
    close_button = tb.Button(addCriminalRecord_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

def add_associations_info():
    KnownAssociate = known_associate_entry.get()
    CriminalGroup = criminal_group_entry.get()
    CriminalID = criminal_ID_entry.get()

    if KnownAssociate and CriminalGroup and CriminalID:
        insert_association(KnownAssociate, CriminalGroup, CriminalID)
        messagebox.showinfo("Success", "Criminal Record data has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")




def add_associations_info_tab():
    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addAssociationInfo_tab = Frame(notebook, bg="white")
    notebook.add(addAssociationInfo_tab, text="Add Association Info")

    # Register the validation function
    validate_name_cmd = addAssociationInfo_tab.register(validate_alpha_input)

    validate_cmd = addAssociationInfo_tab.register(validate_numeric_input)

    tb.Label(addAssociationInfo_tab, text="Known Associate:", font=('Comic Sans', 14),).place(x=70, y=75)
    global known_associate_entry
    known_associate_entry = tb.Entry(addAssociationInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    known_associate_entry.place(x=360, y=70)

    tb.Label(addAssociationInfo_tab, text="Criminal Group:",  font=('Comic Sans', 14)).place(x=70, y=135)
    global criminal_group_entry
    criminal_group_entry = tb.Entry(addAssociationInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    criminal_group_entry.place(x=360, y=130)

    tb.Label(addAssociationInfo_tab, text="Criminal ID:", font=('Comic Sans', 14),).place(x=70, y=195)
    global criminal_ID_entry
    criminal_ID_entry = tb.Entry(addAssociationInfo_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminal_ID_entry.place(x=360, y=190)

    # Submit button
    submit_button = tb.Button(addAssociationInfo_tab, text="Add", bootstyle='darkly', command=add_associations_info)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(addAssociationInfo_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

def add_contact_information():
    PhoneNumber = phone_number_entry.get()
    EmailAddress = email_address_entry.get()
    FaceBook = facebook_ID_entry.get()
    CurrentAddress = current_address_entry.get()
    PreviousAddress = previous_address_entry.get()
    CriminalID = criminal_ID_entry.get()

    if PhoneNumber and EmailAddress and FaceBook and CurrentAddress and PreviousAddress and CriminalID:
        insert_contact_information(PhoneNumber, EmailAddress, FaceBook, CurrentAddress, PreviousAddress, CriminalID)
        messagebox.showinfo("Success", "Contact Information has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")
      


def add_contact_information_tab():
    close_all_tabs()
    stop_camera()

    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addContactInformation_tab = Frame(notebook, bg="white")
    notebook.add(addContactInformation_tab, text="Add Contact Information")

    # Register the validation function
    validate_name_cmd = addContactInformation_tab.register(validate_alpha_input)

    validate_cmd = addContactInformation_tab.register(validate_numeric_input)

    tb.Label(addContactInformation_tab, text="Phone Number:", font=('Comic Sans', 14),).place(x=70, y=75)
    global phone_number_entry
    phone_number_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    phone_number_entry.place(x=360, y=70)

    tb.Label(addContactInformation_tab, text="Email Address:",  font=('Comic Sans', 14)).place(x=70, y=135)
    global email_address_entry
    email_address_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14))
    email_address_entry.place(x=360, y=130)

    tb.Label(addContactInformation_tab, text="FaceBook ID:", font=('Comic Sans', 14),).place(x=70, y=195)
    global facebook_ID_entry
    facebook_ID_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14))
    facebook_ID_entry.place(x=360, y=190)

    tb.Label(addContactInformation_tab, text="Current Address:",  font=('Comic Sans', 14)).place(x=70, y=255)
    global current_address_entry
    current_address_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14))
    current_address_entry.place(x=360, y=250)

    tb.Label(addContactInformation_tab, text="Previous Address:",  font=('Comic Sans', 14)).place(x=70, y=315)
    global previous_address_entry
    previous_address_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14))
    previous_address_entry.place(x=360, y=310)

    tb.Label(addContactInformation_tab, text="Criminal ID:",  font=('Comic Sans', 14)).place(x=70, y=375)
    global criminal_ID_entry
    criminal_ID_entry = tb.Entry(addContactInformation_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminal_ID_entry.place(x=360, y=370)

    # Submit button
    submit_button = tb.Button(addContactInformation_tab, text="Add", bootstyle='darkly', command=add_contact_information)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(addContactInformation_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

def add_case_details():
    CaseNumber = caseNumber_entry.get()
    CourtName = courtName_entry.get()
    SentenceDuration = sentenceDuration_entry.get()
    ApealStatus = apealStatus_entry.get()
    CriminalID = criminalID_entry.get()

    if CaseNumber and CourtName and SentenceDuration and ApealStatus and CriminalID:
        insert_case_details(CaseNumber, CourtName, SentenceDuration, ApealStatus, CriminalID)
        messagebox.showinfo("Success", "Case Details has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")


def add_case_details_tab():
    close_all_tabs()
    stop_camera()

    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addCaseDetails_tab = Frame(notebook, bg="white")
    notebook.add(addCaseDetails_tab, text="Add Case Details")

    # Register the validation function
    validate_name_cmd = addCaseDetails_tab.register(validate_alpha_input)

    validate_cmd = addCaseDetails_tab.register(validate_numeric_input)

    tb.Label(addCaseDetails_tab, text="Case Number:", font=('Comic Sans', 14),).place(x=70, y=75)
    global caseNumber_entry
    caseNumber_entry = tb.Entry(addCaseDetails_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    caseNumber_entry.place(x=360, y=70)

    tb.Label(addCaseDetails_tab, text="Court Name:",  font=('Comic Sans', 14)).place(x=70, y=135)
    global courtName_entry
    courtName_entry = tb.Entry(addCaseDetails_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    courtName_entry.place(x=360, y=130)

    tb.Label(addCaseDetails_tab, text="Sentence Duration:", font=('Comic Sans', 14),).place(x=70, y=195)
    global sentenceDuration_entry
    sentenceDuration_entry = tb.Entry(addCaseDetails_tab, width=30, font=('Arial', 14))
    sentenceDuration_entry.place(x=360, y=190)

    tb.Label(addCaseDetails_tab, text="Apeal Status:",  font=('Comic Sans', 14)).place(x=70, y=255)
    global apealStatus_entry
    apealStatus_entry = tb.Entry(addCaseDetails_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    apealStatus_entry.place(x=360, y=250)

    tb.Label(addCaseDetails_tab, text="Criminal ID:",  font=('Comic Sans', 14)).place(x=70, y=315)
    global criminalID_entry
    criminalID_entry = tb.Entry(addCaseDetails_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminalID_entry.place(x=360, y=310)

    # Submit button
    submit_button = tb.Button(addCaseDetails_tab, text="Add", bootstyle='darkly', command=add_case_details)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(addCaseDetails_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

def add_health_report():
    DateOfReport = report_date_entry.entry.get()
    MedicalConditions = medical_conditions_entry.get()
    MentalHealthStatus = mental_health_status_entry.get()
    PhysicalInjuries = physical_injuries_entry.get()
    Medication = medication_entry.get()
    DoctorName = doctor_name_entry.get()
    HospitalName = hospital_name_entry.get()
    CriminalID = criminal_ID_entry.get()

    if DateOfReport and MedicalConditions and MentalHealthStatus and PhysicalInjuries and Medication and DoctorName and HospitalName and CriminalID:
        insert_health_report(DateOfReport, MedicalConditions, MentalHealthStatus, PhysicalInjuries, Medication, DoctorName, HospitalName, CriminalID)
        messagebox.showinfo("Success", "Health report has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields!.")


def add_health_report_tab():
    close_all_tabs()
    stop_camera()

    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    addHealthReport_tab = Frame(notebook, bg="white")
    notebook.add(addHealthReport_tab, text="Add Health Report")

        # Register the validation function
    validate_name_cmd = addHealthReport_tab.register(validate_alpha_input)

    validate_cmd = addHealthReport_tab.register(validate_numeric_input)
   
    tb.Label(addHealthReport_tab, text="Date of Report:",  font=('Comic Sans', 14)).place(x=70, y=25)
    global report_date_entry
    report_date_entry =  tb.DateEntry(addHealthReport_tab, bootstyle="dark", dateformat='%Y-%m-%d')
    report_date_entry.place(x=360, y=20)

    tb.Label(addHealthReport_tab, text="Medical Conditions:",  font=('Comic Sans', 14)).place(x=70, y=85)
    global medical_conditions_entry
    medical_conditions_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    medical_conditions_entry.place(x=360, y=80)

    tb.Label(addHealthReport_tab, text="Mental Health Status:", font=('Comic Sans', 14),).place(x=70, y=145)
    global mental_health_status_entry
    mental_health_status_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    mental_health_status_entry.place(x=360, y=140)

    tb.Label(addHealthReport_tab, text="Physical Injuries:",  font=('Comic Sans', 14)).place(x=70, y=205)
    global physical_injuries_entry
    physical_injuries_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    physical_injuries_entry.place(x=360, y=200)

    tb.Label(addHealthReport_tab, text="Medication:", font=('Comic Sans', 14)).place(x=70, y=265)
    global medication_entry
    medication_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    medication_entry.place(x=360, y=260)

    tb.Label(addHealthReport_tab, text="Doctor Name:", font=('Comic Sans', 14)).place(x=70, y=330)
    global doctor_name_entry
    doctor_name_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    doctor_name_entry.place(x=360, y=325)

    tb.Label(addHealthReport_tab, text="Hospital Name:", font=('Comic Sans', 14)).place(x=70, y=395)
    global hospital_name_entry
    hospital_name_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    hospital_name_entry.place(x=360, y=390)

    tb.Label(addHealthReport_tab, text="Criminal ID:", font=('Comic Sans', 14)).place(x=70, y=463)
    global criminal_ID_entry
    criminal_ID_entry = tb.Entry(addHealthReport_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    criminal_ID_entry.place(x=360, y=455)

    submit_button = tb.Button(addHealthReport_tab, text="Add", bootstyle='darkly', command=add_health_report)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(addHealthReport_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

# Delete criminal function
def delete_criminals():
    id = ID_entry.get()

    if id:
        delete_criminal(id)

def delete_criminal_tab():
    close_all_tabs()
    stop_camera()

    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')
    notebook.place(x=10, y=90, width=1870, height=920)

    deleteCriminal_tab = Frame(notebook, bg="white")
    notebook.add(deleteCriminal_tab, text="Delete Criminal")

    tb.Label(deleteCriminal_tab, text="Enter the criminal ID you want to delete: ", font=('Comic Sans', 14)).place(x=100, y=225)
    global ID_entry 
    ID_entry = tb.Entry(deleteCriminal_tab, font=('Arial', 14), width=5)
    ID_entry.place(x=610, y=225)

    # Submit button
    submit_button = tb.Button(deleteCriminal_tab, text="Delete", bootstyle='darkly', command=delete_criminals)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(deleteCriminal_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

def submit_criminal():
    FullName = full_name_entry.get()
    DateOfBirth = birth_date_entry.entry.get()
    Age = age_entry.get()
    Gender = gender_entry.get()
    Nationality = nationality_entry.get()
    IdentificationNumber =  ID_number_entry.get()
    LastKnownAddress = last_address_entry.get()
    image_path = img_label.cget("text")
    
    if FullName and DateOfBirth and Age and Gender and Nationality and IdentificationNumber and LastKnownAddress and image_path:
        # Add the criminal to the database
        insert_criminal(FullName, DateOfBirth, Age, Gender, Nationality, IdentificationNumber, LastKnownAddress, image_path)
        messagebox.showinfo("Success", "Criminal data has been submitted!")
    else:
        messagebox.showerror("Error", "Please fill all fields and upload an image.")

# Function to add a new tab for adding criminal

def add_biometric_data_tab():
    close_all_tabs()
    stop_camera()


    # Create the notebook dynamically when the button is clicked
    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')  # Create the notebook dynamically
    notebook.place(x=10, y=90, width=1870, height=920)  # Place the notebook only when needed

    # Create a new frame for the tab content
    addBiometricData_tab = Frame(notebook, bg="white")  # Content of the tab
    notebook.add(addBiometricData_tab, text="Add Biometric Data")  # Add the tab to the notebook

    tb.Label(addBiometricData_tab, text="Facial Image:", font=('Comic Sans', 14)).place(x=70, y=25)
    global img_label
    global img1_label
    global img2_label
    global img3_label
    img_label = tb.Label(addBiometricData_tab, text="No file selected", font=('Comic Sans', 14))
    img_label.place(x=600, y=25)

    img_button = tb.Button(addBiometricData_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=360, y=17, width=200, height=50)

    tb.Label(addBiometricData_tab, text="Fingerprint Data:", font=('Comic Sans', 14)).place(x=70, y=95)

    img1_label = tb.Label(addBiometricData_tab, text="No file selected", font=('Comic Sans', 14))
    img1_label.place(x=600, y=95)

    img_button = tb.Button(addBiometricData_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=360, y=88, width=200, height=50)

    tb.Label(addBiometricData_tab, text="DNA Data:", font=('Comic Sans', 14)).place(x=70, y=165)

    img2_label = tb.Label(addBiometricData_tab, text="No file selected", font=('Comic Sans', 14))
    img2_label.place(x=600, y=165)

    img_button = tb.Button(addBiometricData_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=360, y=162, width=200, height=50)

    tb.Label(addBiometricData_tab, text="Face Encodig:", font=('Comic Sans', 14)).place(x=70, y=235)

    img3_label = tb.Label(addBiometricData_tab, text="No file selected", font=('Comic Sans', 14))
    img3_label.place(x=600, y=235)

    img_button = tb.Button(addBiometricData_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=360, y=236, width=200, height=50)

    tb.Label(addBiometricData_tab, text="Criminal ID: ", font=('Comic Sans', 14)).place(x=70, y=305)
    global ID_entry 
    ID_entry = tb.Entry(addBiometricData_tab, font=('Arial', 14), width=30)
    ID_entry.place(x=360, y=305)

def add_criminal_tab():
    close_all_tabs()
    stop_camera()

    # Create the notebook dynamically when the button is clicked
    global notebook
    notebook = tb.Notebook(root, bootstyle='dark')  # Create the notebook dynamically
    notebook.place(x=10, y=90, width=1870, height=920)  # Place the notebook only when needed

    # Create a new frame for the tab content
    addCriminal_tab = Frame(notebook, bg="white")  # Content of the tab
    notebook.add(addCriminal_tab, text="Add Criminal")  # Add the tab to the notebook
    
    # Register the validation function
    validate_name_cmd = addCriminal_tab.register(validate_alpha_input)

    tb.Label(addCriminal_tab, text="Full Name:", font=('Comic Sans', 14),).place(x=70, y=25)
    global full_name_entry
    full_name_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    full_name_entry.place(x=360, y=20)

    tb.Label(addCriminal_tab, text="Date of Birth:",  font=('Comic Sans', 14)).place(x=70, y=85)
    global birth_date_entry
    birth_date_entry =  tb.DateEntry(addCriminal_tab, bootstyle="dark", dateformat='%Y-%m-%d')
    birth_date_entry.place(x=360, y=80)

    # Bind the validation function to the event when the date is selected and when the focus is lost
    birth_date_entry.bind("<<DateEntrySelected>>", validate_date)
    birth_date_entry.bind("<FocusOut>", validate_date)

    tb.Label(addCriminal_tab, text="Age:", font=('Comic Sans', 14)).place(x=70, y=145)
    global age_entry
    # Register the validation function
    validate_cmd = addCriminal_tab.register(validate_numeric_input)
    age_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14),validate="key", validatecommand=(validate_cmd, "%d", "%P"))
    age_entry.place(x=360, y=140)

    tb.Label(addCriminal_tab, text="Gender:", font=('Comic Sans', 14)).place(x=70, y=205)
    global gender_entry
    gender_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    gender_entry.place(x=360, y=200)

    tb.Label(addCriminal_tab, text="Nationality:", font=('Comic Sans', 14)).place(x=70, y=265)
    global nationality_entry
    nationality_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    nationality_entry.place(x=360, y=260)

    tb.Label(addCriminal_tab, text="Identification Number:", font=('Comic Sans', 14)).place(x=70, y=330)
    global ID_number_entry
    ID_number_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14))
    ID_number_entry.place(x=360, y=325)

    tb.Label(addCriminal_tab, text="Last Address:", font=('Comic Sans', 14)).place(x=70, y=395)
    global last_address_entry
    last_address_entry = tb.Entry(addCriminal_tab, width=30, font=('Arial', 14), validate="key", validatecommand=(validate_name_cmd, "%d", "%S"))
    last_address_entry.place(x=360, y=390)

    tb.Label(addCriminal_tab, text="Upload Image:", font=('Comic Sans', 14)).place(x=70, y=460)
    global img_label
    img_label = tb.Label(addCriminal_tab, text="No file selected", font=('Comic Sans', 14))
    img_label.place(x=700, y=460)

    img_button = tb.Button(addCriminal_tab, text="Choose File", bootstyle='darkly', command=upload_image)
    img_button.place(x=360, y=460, width=200, height=50)


    # Submit button
    submit_button = tb.Button(addCriminal_tab, text="   Add   ", bootstyle='darkly', command=submit_criminal)
    submit_button.place(x=1580, y=810, width=100, height=60)

    # Close Tab button
    close_button = tb.Button(addCriminal_tab, text=" Close Tab ", bootstyle='darkly', command= close_all_tabs)
    close_button.place(x=1700, y=810, width=150, height=60)

    notebook.lift()

# Flag to track menu visibility
menu_open = False

# Toggle function to show/hide menu
def toggle_menu(event):
    global menu_open
    if not menu_open:
        menu.post(addInfo.winfo_rootx(), addInfo.winfo_rooty() + addInfo.winfo_height())  # Show at button position
        menu_open = True
    else:
        menu.unpost()  # Close the menu
        menu_open = False

# Making a window
root = tb.Window(themename="darkly")
root.title("Criminal Detection System")
root.iconbitmap('D:/UNI Project/Icons/window.ico')
root.geometry('1920x1080')

root.withdraw()  # Hide the main window initially

notebook1 = tb.Notebook(root, bootstyle='dark')
camera_tab = Frame(notebook1, bg="white")
lbl_video = tb.Label(camera_tab)

def handle_login():
    username = username_entry.get()
    password = password_entry.get()
    if validate_user(username, password):
        messagebox.showinfo("Success", "Login successful!")
        login_window.destroy()
        root.deiconify()        # Show the main application window

        #start_program()  # Call the function that launches the main application
    else:
        messagebox.showerror("Error", "Invalid credentials. Please try again.")

def icon(iconName) :

    return ImageTk.PhotoImage(Image.open(f"D:/Criminal Detection System/Icons/{iconName}").resize((50, 50)))


# Load icons
start_icon = icon('start.png')

stop_icon = icon('stop.png')
add_icon = icon('add.png')
update_icon = icon('update.png')
delete_icon = icon('delete.png')
show_icon = icon('show db.png')
add_info = icon('info.png')
add_record = icon('record.png')
add_biometric = icon('biometric.png')
add_contact = icon('contact info.png')
add_association = icon('association.png')
add_caseDetails = icon('case details.png')
add_healthReport = icon('health.png')
add_guarantorInfo = icon('guarantor.png')





# Create the Notebook (move it outside of the function)
#notebook = tb.Notebook(root, bootstyle='dark')
#notebook.place(x=10, y=90, width=900, height=800)  # Adjust the size of the notebook

login_window = Toplevel(root)
login_window.title("Login Window")
login_window.iconbitmap('D:/UNI Project/Icons/window.ico')
login_window.geometry('1920x1080')
login_window.grab_set()  # Ensure focus is on the login window


tb.Label(login_window, text="Username:", font=('Arial', 14)).place(x=650, y=400)
username_entry = tb.Entry(login_window, width=30, font=('Arial', 14))
username_entry.place(x=800, y=400)

tb.Label(login_window, text="Password:", font=('Arial', 14)).place(x=650, y=500)
password_entry = tb.Entry(login_window, width=30, font=('Arial', 14), show='*')
password_entry.place(x=800, y=500)

tb.Button(login_window, text="Login", command=handle_login, bootstyle='darkly').place(x=930, y=700, width=100, height=60)



create_crime_type_pie_chart(root, 20, 170)
create_crime_trends_line_chart(root, 20, 600)
create_nationality_bar_chart(root, 497, 170)
create_gender_distribution_chart(root, 975, 170)
create_age_distribution_histogram(root, 1450, 170)
create_crimes_by_security_zone_chart(root, 497, 600)
create_common_crime_locations_chart(root, 975, 600)
create_criminal_associations_chart(root, 1450, 600)

total_criminals_number = get_total_criminals()

# Define a new style with a custom background color
style = tb.Style()
style.configure('Custom.TLabel', background='#343a40', foreground='white', font=('Helvetica', 12))

total_criminal_lbl = tb.Label(root, text=f"   Number of Criminals in Database:  {total_criminals_number}   ", font=('Helvatica', 14), style='Custom.TLabel')
total_criminal_lbl.place(x=20, y=90, height=60)

# Create the MenuButton
addInfo = tb.Menubutton(root, image=add_info, bootstyle='darkly', text=' Add Info', compound='left')
addInfo.place(x=10, y=10, height=60, width=200)

separator1 = tb.Separator(root, orient=VERTICAL)
separator1.place(x=215, y=5, height=70)

startCamera = tb.Button(root, image=start_icon, bootstyle='darkly', text=' Live Detection', compound='left', command=start_camera_tab)
startCamera.place(x=220, y=10, height=60, width=200)

separator2 = tb.Separator(root, orient=VERTICAL)
separator2.place(x=425, y=5, height=70)

#stopCamera = tb.Button(root, image=stop_icon, bootstyle='darkly', text=' Stop Camera', compound='left', command=stop_camera)
#stopCamera.place(x=430, y=10, height=60, width=200)

#separator3 = tb.Separator(root, orient=VERTICAL)
#separator3.place(x=635, y=5, height=70)

show_database = tb.Button(root, image=show_icon, bootstyle='darkly', text=' Show Database', compound='left', command=show_database_tab)
show_database.place(x=430, y=10, height=60, width=210)

# Create a Menu for the MenuButton
menu = Menu(addInfo, tearoff=0)

# Add commands to the Menu with icons
menu.add_command(label=" Add Criminal", image=add_icon, compound="left", command=add_criminal_tab)
menu.add_separator()
#menu.add_command(label=" Update Criminal", image=update_icon, compound="left", command=update_criminal_tab)
#menu.add_separator()
menu.add_command(label=" Delete Criminal", image=delete_icon, compound="left", command=delete_criminal_tab)
menu.add_separator()
menu.add_command(label=" Add Criminal Record", image=add_record, compound="left", command=add_criminal_record_tab)
menu.add_separator()
menu.add_command(label=" Add Case Details", image=add_caseDetails, compound="left", command=add_case_details_tab)
menu.add_separator()
menu.add_command(label=" Add Biometric Data", image=add_biometric, compound="left", command=add_biometric_data_tab)
menu.add_separator()
menu.add_command(label=" Add Contact Info", image=add_contact, compound="left", command=add_contact_information_tab)
menu.add_separator()
menu.add_command(label=" Add Association Info", image=add_association, compound="left", command=add_associations_info_tab)
menu.add_separator()
menu.add_command(label=" Add Health Report", image=add_healthReport, compound="left", command=add_health_report_tab)
menu.add_separator()
menu.add_command(label=" Add Guarantor Report", image=add_guarantorInfo, compound="left", command=add_guarantor_info_tab)

# Bind the MenuButton click event to toggle the menu
addInfo.bind("<Button-1>", toggle_menu)




root.mainloop()

