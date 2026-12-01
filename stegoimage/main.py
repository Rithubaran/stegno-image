import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os

# Set the theme and color
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SteganographyApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Steganography Tool")
        self.geometry("500x450")
        self.selected_path = None

        # --- UI Layout ---
        self.label = ctk.CTkLabel(self, text="Image Steganography", font=("Roboto", 24))
        self.label.pack(pady=20)

        # File Loading Section
        self.load_btn = ctk.CTkButton(self, text="Load Image", command=self.load_image)
        self.load_btn.pack(pady=10)

        self.file_label = ctk.CTkLabel(self, text="No file selected", text_color="gray")
        self.file_label.pack(pady=5)

        # Message Input
        self.msg_entry = ctk.CTkEntry(self, placeholder_text="Enter secret message here...", width=350)
        self.msg_entry.pack(pady=20)

        # Action Buttons
        self.encode_btn = ctk.CTkButton(self, text="Hide & Download Image",
                                        fg_color="#2ecc71", hover_color="#27ae60",
                                        command=self.handle_encode)
        self.encode_btn.pack(pady=10)

        self.decode_btn = ctk.CTkButton(self, text="Read Hidden Message",
                                        fg_color="#3498db", hover_color="#2980b9",
                                        command=self.handle_decode)
        self.decode_btn.pack(pady=10)

    # --- Logic Functions ---

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if path:
            self.selected_path = path
            self.file_label.configure(text=os.path.basename(path), text_color="white")

    def text_to_bin(self, text):
        return ''.join(format(ord(i), '08b') for i in text)

    def handle_encode(self):
        if not self.selected_path or not self.msg_entry.get():
            messagebox.showwarning("Input Error", "Please load an image and enter a message!")
            return

        # LSB Encoding Logic
        img = Image.open(self.selected_path).convert('RGB')
        binary_data = self.text_to_bin(self.msg_entry.get()) + '1111111111111110'
        pixels = img.load()

        width, height = img.size
        idx = 0

        try:
            for y in range(height):
                for x in range(width):
                    if idx < len(binary_data):
                        r, g, b = pixels[x, y]
                        r = (r & ~1) | int(binary_data[idx])
                        pixels[x, y] = (r, g, b)
                        idx += 1

            save_path = filedialog.asksaveasfilename(defaultextension=".png",
                                                     initialfile="secret_image.png",
                                                     filetypes=[("PNG files", "*.png")])
            if save_path:
                img.save(save_path)
                messagebox.showinfo("Success", f"Stego image 'downloaded' to:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def handle_decode(self):
        path = filedialog.askopenfilename(filetypes=[("PNG files", "*.png")])
        if not path: return

        img = Image.open(path)
        pixels = img.load()
        bin_str = ""
        for y in range(img.height):
            for x in range(img.width):
                r, g, b = pixels[x, y]
                bin_str += str(r & 1)

        # Convert bits back to chars
        chars = [bin_str[i:i + 8] for i in range(0, len(bin_str), 8)]
        msg = ""
        for byte in chars:
            if byte in ["11111111", "11111110"]: break
            msg += chr(int(byte, 2))

        messagebox.showinfo("Decoded Message", f"The hidden text is:\n\n{msg}")


if __name__ == "__main__":
    app = SteganographyApp()
    app.mainloop()