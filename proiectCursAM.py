import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw
import numpy as np
import cv2
from sklearn.cluster import KMeans

class ColorFillApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Color Fill App")
        self.root.state('zoomed')
        
        # Frame principal orizontal : canvas + paleta
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Frame pentru canvas (pe stanga)
        self.canvas = tk.Canvas(self.main_frame, bg="white")
        self.canvas.pack(side="left", fill=tk.BOTH, expand=True)
        

        # Frame pentru paleta (pe dreapta, vertical)
        self.palette_frame = tk.Frame(self.main_frame, bg="white")
        self.palette_frame.pack(side="right", fill="y", padx=10)

        # Label pentru a afisa culoarea selectata
        self.preview = tk.Label(self.palette_frame, text="Culoare \nselectata", bg="white", width=6)
        self.preview.pack(pady=10)
        

        #culoare setatain mod automat
        self.current_color = (255, 255, 255)

        #Initializare variabile
        self.check_button = None
        self.image_tk = None
        self.palette_buttons = [] 
        
        self.menu_frame = tk.Frame(self.root)
        self.menu_frame.pack(pady=10)
        
        #Setarea checkbox ului pe False sau True
        self.use_original_size = tk.BooleanVar(value=False)

        #Butoanele din meniul de jos
        tk.Checkbutton(self.menu_frame, text="Use original image size", variable=self.use_original_size).pack(side="left", padx= 10)
        tk.Button(self.menu_frame, text="Upload Picture", command=self.upload_picture).pack(side = "left", padx= 10)
        tk.Button(self.menu_frame, text="Check Completion", command=self.check_completion).pack(side="left", padx=10)
        tk.Button(self.menu_frame, text="Save Image", command=self.save_image).pack(side="left", padx=10)

        #Label pentru a afisa coordonatele
        self.coord_label = tk.Label(self.menu_frame, text="Coordonate: (x, y)")
        self.coord_label.pack(anchor="e", padx=20)
        
        #Apelari ale functiilor in functie de actiuni
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.update_coordonates)

    def update_coordonates(self, event):
        x, y = event.x, event.y
        w, h = self.display_img.size if hasattr(self, 'display_img') else (0, 0)

        if w <= x < w * 2 and 0 <= y < h:
            local_x = x - w
            local_y = y
            self.coord_label.config(text=f"Coordonate: ({local_y}, {local_x})")
        elif 0 <= x < w and 0 <= y < h:
            self.coord_label.config(text=f"Coordonate: Original ({y}, {x})")
        else:
            self.coord_label.config(text="Coordonate: in afara imaginii")
    
    def upload_picture(self):

        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png *.jpeg *.bmp")])
        if not file_path:
            return

        image = cv2.imread(file_path)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        if not self.use_original_size.get():
            image = cv2.resize(image, (300, 300))
        else:
            screen_width = self.canvas.winfo_width() / 2
            screen_height = self.canvas.winfo_height()
            h, w = image.shape[:2]
            scale = min(screen_width / w, screen_height / h)
            image = cv2.resize(image, (int(scale * w ), int(scale * h)))

        self.original_img = image.copy()
        self.outline_img = self.draw_contour(image.copy(), 20)

        self.display_img = Image.fromarray(self.outline_img)
        self.color_img = Image.new("RGB", self.display_img.size, "white")
        self.color_img.paste(self.display_img, mask=None)

        self.palette = self.extract_palette(image, 20)
                
        for i in self.palette:
            if tuple(i) == (0, 0, 0):
                i[2] = 1  # in caz de negru total, il modifica pentru a lasa 0 0 0 pentru contur

        self.show_palette()

        self.create_canvas()

    def extract_palette(self, img, tolerance=30):
        pixels = img.reshape(-1, 3)
        kmeans = KMeans(n_clusters=min(20, len(np.unique(pixels, axis=0)) // 2), random_state=42, n_init=10)
        kmeans.fit(pixels)
        return np.uint8(kmeans.cluster_centers_)
    
    def show_palette(self):
        for btn in self.palette_buttons:
            btn.destroy()
        self.palette_buttons.clear()

        for idx, color in enumerate(self.palette):
            hex_color = '#%02x%02x%02x' % tuple(color)
            btn = tk.Button(self.palette_frame, bg=hex_color, width=6, height=1, command=lambda c=tuple(color): self.select_color(c))
            btn.pack(pady=2)
            self.palette_buttons.append(btn)

    def select_color(self, color):
        print(color)
        self.current_color = color
        hex_color = '#%02x%02x%02x' % color
        self.preview.config(bg=hex_color)


    def draw_contour(self, img, color_tolerance=30):
        if img is None:
            raise ValueError("Imaginea nu a putut fi incarcata!")
        
        h, w, _ = img.shape
        
        # Imagine alba initiala
        result = np.full((h, w, 3), 255, dtype=np.uint8)
        
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                pixel = img[y, x]
                
                # Comparam cu pixelii de sus, jos, stanga, dreapta
                neighbors = [
                    img[y - 1, x], 
                    img[y + 1, x], 
                    img[y, x - 1], 
                    img[y, x + 1]
                ]
                
                for neighbor in neighbors:
                    diff = np.linalg.norm(pixel.astype(np.int32) - neighbor.astype(np.int32))
                    if diff > color_tolerance:
                        # Daca difereta de culoare e suficient de mare, se scrie un un punct negru
                        result[y, x] = (0, 0, 0)
                        break
        return result

    def create_canvas(self):
        w, h = self.display_img.size

        combined = Image.new("RGB", (w * 2, h), (255, 255, 255))
        combined.paste(Image.fromarray(self.original_img), (0, 0))
        combined.paste(self.color_img, (w, 0))

        self.combined_img = combined
        
        self.image_tk = ImageTk.PhotoImage(combined)
        self.canvas.create_image(0, 0, anchor="nw", image=self.image_tk)

    def on_click(self, event):
        x, y = event.x, event.y
        w, h = self.display_img.size

        # Verificam daca s-a dat click pe zona de colorat (dreapta imaginii)
        if w <= x < w * 2 and 0 <= y < h:
            local_x = x - w
            local_y = y

            target_color = self.color_img.getpixel((local_x, local_y))

            # Nu coloram peste contururi
            if target_color == (0, 0, 0):
                return

            if target_color == self.current_color:
                return  # Daca deja are culoarea selectata, nu facem nimic

            # algoritmul flood fill
            pixels = self.color_img.load()
            width, height = self.color_img.size

            stack = [(local_x, local_y)]

            while stack:
                x0, y0 = stack.pop()

                # Verificam daca coordonatele sunt in interiorul imaginii
                if x0 < 0 or x0 >= width or y0 < 0 or y0 >= height:
                    continue

                current = pixels[x0, y0]

                # Continuam doar daca pixelul are culoarea initiala 
                if current != target_color:
                    continue

                # Coloram pixelul
                pixels[x0, y0] = self.current_color

                # Adaugam vecinii in stiva
                stack.append((x0 + 1, y0))
                stack.append((x0 - 1, y0))
                stack.append((x0, y0 + 1))
                stack.append((x0, y0 - 1))

            # Dupa colorare, refacem imaginea din canvas
            self.create_canvas()


    def check_completion(self):
        filled = np.array(self.color_img)
        original = np.array(self.original_img)
        outline = np.array(self.outline_img)
        h, w = outline.shape[:2]

        for y in range(h):
            for x in range(w):
                if all(filled[y, x] == [0, 0, 0]):
                    continue
                diff = np.linalg.norm(filled[y, x].astype(np.int32) - original[y, x].astype(np.int32))
                if diff > 30:
                    #Verificare pentru a vedea unde nu este corect completat
                    print(filled[y][x], original[y][x], y, x)
                    messagebox.showinfo("Verificare", f"Imaginea nu este complet corecta inca! \nIn zona {y, x} este gresit!")
                    return
        messagebox.showinfo("Felicitari!", "Ai completat corect imaginea!")

    def save_image(self, event=None):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            title="Save Image As"
        )
        if file_path:
            self.color_img.save(file_path)
            messagebox.showinfo("Salvat", f"Imaginea a fost salvata ca:\n{file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ColorFillApp(root)
    root.geometry("1000x700")
    root.mainloop()