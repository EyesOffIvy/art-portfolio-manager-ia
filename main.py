import os
import json
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
from jinja2 import Environment, FileSystemLoader
from PIL import Image, ImageTk

# Function for splash screen that adjusts to image size
def show_splash_screen(image_path, duration=2000):
    splash_root = tk.Tk()
    splash_root.overrideredirect(True)  # Remove window decorations

    # Load the image
    image = Image.open(image_path)
    photo = ImageTk.PhotoImage(image)

    # Create label with image
    label = tk.Label(splash_root, image=photo)
    label.pack()

    # Resize window to fit image
    splash_root.geometry(f"{image.width}x{image.height}")

    # Center the splash screen
    x = (splash_root.winfo_screenwidth() // 2) - (image.width // 2)
    y = (splash_root.winfo_screenheight() // 2) - (image.height // 2)
    splash_root.geometry(f"{image.width}x{image.height}+{x}+{y}")

    # Show splash screen for specified duration
    splash_root.after(duration, splash_root.destroy)
    splash_root.mainloop()

# Main code execution
if __name__ == "__main__":
    # Path to your splash image
    splash_image_path = r"/Users/calebmedina/Downloads/art_portfolio_manager/Output/AMA.jpg"  # Replace with your image path

    # Show the splash screen first
    show_splash_screen(splash_image_path)

    # Now proceed with your main application code
    # CONFIGURATION
    #DATA_FILE = 'entries.json'
    #IMAGES_FOLDER = 'images'
    #TEMPLATE_FOLDER = 'templates'
    #OUTPUT_FOLDER = 'output'

    DATA_FILE = 'entries.json'
    IMAGES_FOLDER = 'images'
    TEMPLATE_FOLDER = os.path.join(os.getcwd(), 'templates')
    OUTPUT_FOLDER = 'output'

    # Ensure folders exist
    os.makedirs(IMAGES_FOLDER, exist_ok=True)
    os.makedirs(TEMPLATE_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # Load existing entries
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            entries = json.load(f)
    else:
        entries = []

    def save_entries():
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(entries, f, indent=4)

    # Load Jinja2 environment
    print("Template folder path:", os.path.abspath(TEMPLATE_FOLDER))

    env = Environment(loader=FileSystemLoader(TEMPLATE_FOLDER))
    print("Current working directory:", os.getcwd())
    print("Template folder exists:", os.path.exists(TEMPLATE_FOLDER))
    print("Template file exists:", os.path.exists(os.path.join(TEMPLATE_FOLDER, "porto_template.html")))

    template = env.get_template('porto_template.html')

    # GUI functions
    def refresh_list():
        listbox.delete(0, tk.END)
        for idx, entry in enumerate(entries):
            display_text = f"{entry['filename']} - {entry.get('title', '')}"
            listbox.insert(tk.END, display_text)

    def add_image():
        filepath = filedialog.askopenfilename(title='Select Image', filetypes=[('Image Files', '*.png *.jpg *.jpeg *.gif')])
        if filepath:
            filename = os.path.basename(filepath)
            dest_path = os.path.join(IMAGES_FOLDER, filename)
            try:
                shutil.copy(filepath, dest_path)
                # Add entry
                entry = {
                    'filename': filename,
                    'title': '',
                    'description': '',
                    'tags': []
                }
                entries.append(entry)
                refresh_list()
                save_entries()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def edit_entry():
        selected = listbox.curselection()
        if selected:
            index = selected[0]
            entry = entries[index]
            # Edit title
            new_title = simpledialog.askstring("Edit Title", "Title:", initialvalue=entry.get('title', ''))
            if new_title is not None:
                entry['title'] = new_title
            # Edit description
            new_desc = simpledialog.askstring("Edit Description", "Description:", initialvalue=entry.get('description', ''))
            if new_desc is not None:
                entry['description'] = new_desc
            # Edit tags
            new_tags = simpledialog.askstring("Edit Tags", "Tags (comma separated):", initialvalue=', '.join(entry.get('tags', [])))
            if new_tags is not None:
                entry['tags'] = [tag.strip() for tag in new_tags.split(',')]
            entries[index] = entry
            refresh_list()
            save_entries()
        else:
            messagebox.showinfo("Info", "Select an item to edit.")

    def delete_entry():
        selected = listbox.curselection()
        if selected:
            index = selected[0]
            confirm = messagebox.askyesno("Confirm Delete", "Delete selected entry?")
            if confirm:
                filename = entries[index]['filename']
                filepath = os.path.join(IMAGES_FOLDER, filename)
                if os.path.exists(filepath):
                    os.remove(filepath)
                del entries[index]
                refresh_list()
                save_entries()
        else:
            messagebox.showinfo("Info", "Select an item to delete.")

    def generate_portfolio():
        # Generate the HTML file using current entries
        html_content = template.render(images=entries)
        output_path = os.path.join(OUTPUT_FOLDER, 'index.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        messagebox.showinfo("Success", f"Portfolio generated at {output_path}")

    # Build GUI
    root = tk.Tk()
    root.title("Alicia Medina Art --  Portfolio Manager")

    frame = ttk.Frame(root, padding=10)
    frame.pack(fill=tk.BOTH, expand=True)

    # Listbox to show entries
    listbox = tk.Listbox(frame)
    listbox.pack(fill=tk.BOTH, expand=True)

    # Buttons
    btn_frame = ttk.Frame(frame)
    btn_frame.pack(fill=tk.X, pady=5)

    add_btn = ttk.Button(btn_frame, text="Add Image", command=add_image)
    add_btn.pack(side=tk.LEFT, padx=5)

    edit_btn = ttk.Button(btn_frame, text="Edit Selected", command=edit_entry)
    edit_btn.pack(side=tk.LEFT, padx=5)

    delete_btn = ttk.Button(btn_frame, text="Delete Selected", command=delete_entry)
    delete_btn.pack(side=tk.LEFT, padx=5)

    generate_btn = ttk.Button(btn_frame, text="Generate Portfolio", command=generate_portfolio)
    generate_btn.pack(side=tk.RIGHT, padx=5)

    refresh_list()

    root.mainloop()