import os
import shutil
import zipfile
import tempfile
import tkinter as tk

from tkinter import filedialog, messagebox
from cryptography.fernet import Fernet, InvalidToken

# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()
root.title("Advanced Secure Folder Encryptor")
root.geometry("700x550")
root.config(bg="#1e1e1e")

# =========================================================
# TITLE
# =========================================================

title = tk.Label(
    root,
    text="Secure File & Folder Encryptor or Decryptor",
    font=("Arial", 22, "bold"),
    bg="#1e1e1e",
    fg="white"
)

title.pack(pady=20)

# =========================================================
# STATUS LABEL
# =========================================================

status_label = tk.Label(
    root,
    text="Ready",
    font=("Arial", 11),
    bg="#1e1e1e",
    fg="cyan"
)

status_label.pack(pady=10)

# =========================================================
# BUTTON STYLE
# =========================================================

btn_style = {
    "font": ("Arial", 12, "bold"),
    "width": 32,
    "height": 2,
    "bg": "#4CAF50",
    "fg": "white",
    "cursor": "hand2"
}

# =========================================================
# PROGRESS WINDOW
# =========================================================

def show_progress(title_text, message):

    progress = tk.Toplevel(root)

    progress.title(title_text)
    progress.geometry("450x150")
    progress.config(bg="white")

    label = tk.Label(
        progress,
        text=message,
        font=("Arial", 14, "bold"),
        bg="white"
    )

    label.pack(pady=40)

    progress.update()

    return progress, label

# =========================================================
# ENCRYPT FILE
# =========================================================

def encrypt_file():

    file_path = filedialog.askopenfilename()

    if not file_path:
        return

    try:

        progress, label = show_progress(
            "Encryption",
            "Encrypting File..."
        )

        # Generate unique key
        key = Fernet.generate_key()

        fernet = Fernet(key)

        # Save key
        key_path = os.path.splitext(file_path)[0] + ".key"

        with open(key_path, "wb") as key_file:
            key_file.write(key)

        # Read file
        with open(file_path, "rb") as file:
            original_data = file.read()

        # Store extension
        extension = os.path.splitext(file_path)[1]

        combined_data = extension.encode() + b"|||" + original_data

        # Encrypt
        encrypted_data = fernet.encrypt(combined_data)

        # Save encrypted file
        encrypted_path = os.path.splitext(file_path)[0] + ".enc"

        with open(encrypted_path, "wb") as enc_file:
            enc_file.write(encrypted_data)

        # Delete original file
        os.remove(file_path)

        progress.destroy()

        messagebox.showinfo(
            "Success",
            f"""
File Encrypted Successfully!

Encrypted File:
{encrypted_path}

Generated Key:
{key_path}
            """
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Encryption Failed!\n\n{str(e)}"
        )

# =========================================================
# DECRYPT FILE
# =========================================================

def decrypt_file():

    file_path = filedialog.askopenfilename(
        filetypes=[("Encrypted Files", "*.enc")]
    )

    if not file_path:
        return

    key_path = filedialog.askopenfilename(
        title="Select Key File",
        filetypes=[("Key Files", "*.key")]
    )

    if not key_path:
        return

    try:

        progress, label = show_progress(
            "Decryption",
            "Decrypting File..."
        )

        # Load key
        with open(key_path, "rb") as key_file:
            key = key_file.read()

        fernet = Fernet(key)

        # Read encrypted data
        with open(file_path, "rb") as enc_file:
            encrypted_data = enc_file.read()

        # Decrypt
        decrypted_data = fernet.decrypt(encrypted_data)

        # Restore extension
        extension, original_data = decrypted_data.split(b"|||", 1)

        extension = extension.decode()

        restored_file = os.path.splitext(file_path)[0] + extension

        with open(restored_file, "wb") as output_file:
            output_file.write(original_data)

        # Delete encrypted file
        os.remove(file_path)

        progress.destroy()

        messagebox.showinfo(
            "Success",
            f"""
File Decrypted Successfully!

Restored File:
{restored_file}
            """
        )

    except InvalidToken:

        messagebox.showerror(
            "Error",
            "Invalid Key!\n\nWrong Key Selected."
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Decryption Failed!\n\n{str(e)}"
        )

# =========================================================
# ENCRYPT WHOLE FOLDER
# =========================================================

def encrypt_folder():

    folder_path = filedialog.askdirectory()

    if not folder_path:
        return

    try:

        folder_name = os.path.basename(folder_path)

        parent_directory = os.path.dirname(folder_path)

        progress, label = show_progress(
            "Folder Encryption",
            "Compressing Folder..."
        )

        # =================================================
        # STEP 1 : CREATE ZIP
        # =================================================

        temp_zip = os.path.join(
            parent_directory,
            folder_name + ".zip"
        )

        with zipfile.ZipFile(
            temp_zip,
            "w",
            zipfile.ZIP_DEFLATED
        ) as zipf:

            for root_dir, dirs, files in os.walk(folder_path):

                for file in files:

                    file_path = os.path.join(root_dir, file)

                    arcname = os.path.relpath(
                        file_path,
                        folder_path
                    )

                    zipf.write(file_path, arcname)

        label.config(text="Generating Folder Key...")
        progress.update()

        # =================================================
        # STEP 2 : GENERATE SINGLE KEY
        # =================================================

        key = Fernet.generate_key()

        fernet = Fernet(key)

        key_path = os.path.join(
            parent_directory,
            folder_name + ".key"
        )

        with open(key_path, "wb") as key_file:
            key_file.write(key)

        label.config(text="Encrypting Complete Folder...")
        progress.update()

        # =================================================
        # STEP 3 : READ ZIP
        # =================================================

        with open(temp_zip, "rb") as zip_file:
            zip_data = zip_file.read()

        # Encrypt zip
        encrypted_data = fernet.encrypt(zip_data)

        # =================================================
        # STEP 4 : SAVE AS .enc
        # =================================================

        encrypted_folder_path = os.path.join(
            parent_directory,
            folder_name + ".enc"
        )

        with open(encrypted_folder_path, "wb") as enc_file:
            enc_file.write(encrypted_data)

        # =================================================
        # STEP 5 : DELETE ORIGINALS
        # =================================================

        os.remove(temp_zip)

        shutil.rmtree(folder_path)

        progress.destroy()

        messagebox.showinfo(
            "Success",
            f"""
Whole Folder Encrypted Successfully!

Encrypted Folder:
{encrypted_folder_path}

Generated Key:
{key_path}

Original Folder Removed.
            """
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Folder Encryption Failed!\n\n{str(e)}"
        )

# =========================================================
# DECRYPT WHOLE FOLDER
# =========================================================

def decrypt_folder():

    encrypted_file = filedialog.askopenfilename(
        filetypes=[("Encrypted Folder", "*.enc")]
    )

    if not encrypted_file:
        return

    key_path = filedialog.askopenfilename(
        title="Select Folder Key",
        filetypes=[("Key Files", "*.key")]
    )

    if not key_path:
        return

    try:

        progress, label = show_progress(
            "Folder Decryption",
            "Decrypting Folder..."
        )

        # =================================================
        # LOAD KEY
        # =================================================

        with open(key_path, "rb") as key_file:
            key = key_file.read()

        fernet = Fernet(key)

        # =================================================
        # READ ENCRYPTED DATA
        # =================================================

        with open(encrypted_file, "rb") as enc_file:
            encrypted_data = enc_file.read()

        # =================================================
        # DECRYPT
        # =================================================

        zip_data = fernet.decrypt(encrypted_data)

        # =================================================
        # SAVE TEMP ZIP
        # =================================================

        folder_name = os.path.splitext(
            os.path.basename(encrypted_file)
        )[0]

        parent_directory = os.path.dirname(encrypted_file)

        temp_zip = os.path.join(
            parent_directory,
            folder_name + "_temp.zip"
        )

        with open(temp_zip, "wb") as zip_file:
            zip_file.write(zip_data)

        label.config(text="Restoring Folder...")
        progress.update()

        # =================================================
        # EXTRACT ZIP
        # =================================================

        restore_folder = os.path.join(
            parent_directory,
            folder_name
        )

        with zipfile.ZipFile(temp_zip, "r") as zipf:
            zipf.extractall(restore_folder)

        # =================================================
        # CLEANUP
        # =================================================

        os.remove(temp_zip)

        os.remove(encrypted_file)

        progress.destroy()

        messagebox.showinfo(
            "Success",
            f"""
Folder Decrypted Successfully!

Restored Folder:
{restore_folder}
            """
        )

    except InvalidToken:

        messagebox.showerror(
            "Error",
            "Invalid Key!\n\nWrong Key Selected."
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Folder Decryption Failed!\n\n{str(e)}"
        )
def close_application():

   result = messagebox.askyesno(
       "Exit",
       "Are you sure you want to exit?"
    )

   if result:
        root.destroy()       

# =========================================================
# BUTTONS
# =========================================================

tk.Button(
    root,
    text="Encrypt File",
    command=encrypt_file,
    **btn_style
).pack(pady=12)

tk.Button(
    root,
    text="Decrypt File",
    command=decrypt_file,
    **btn_style
).pack(pady=12)

tk.Button(
    root,
    text="Encrypt Whole Folder",
    command=encrypt_folder,
    **btn_style
).pack(pady=12)

tk.Button(
    root,
    text="Decrypt Whole Folder",
    command=decrypt_folder,
    **btn_style
).pack(pady=12)

# =========================================================
# EXIT BUTTON
# =========================================================

# =========================================================
# EXIT BUTTON
# =========================================================

tk.Button(
    root,
    text="Exit",
    command=close_application,
    font=("Arial", 12, "bold"),
    width=32,
    height=2,
    bg="red",
    fg="white",
    cursor="hand2"
).pack(pady=25)
# =========================================================
# RUN APP
# =========================================================

root.mainloop()
