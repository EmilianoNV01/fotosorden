import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
from datetime import datetime
import subprocess


class RenombradorImagenesGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Renombrador de Imágenes")
        self.root.geometry("700x600")
        self.root.resizable(True, True)

        # Variables
        self.carpeta_seleccionada = tk.StringVar()
        self.prefijo = tk.StringVar(value="img")
        self.contador_inicial = tk.IntVar(value=1)
        self.digitos = tk.IntVar(value=4)

        self.extensiones = {
            '.jpg': tk.BooleanVar(value=True),
            '.jpeg': tk.BooleanVar(value=True),
            '.png': tk.BooleanVar(value=True),
            '.gif': tk.BooleanVar(value=True),
            '.bmp': tk.BooleanVar(value=True),
            '.tiff': tk.BooleanVar(value=True),
            '.webp': tk.BooleanVar(value=True),
            '.svg': tk.BooleanVar(value=False)
        }

        self.setup_ui()

    # ================= UI =================

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.grid(sticky="nsew")

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        ttk.Label(
            main_frame,
            text="Renombrador de Imágenes",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=3, pady=15)

        # -------- Carpeta --------
        frame_carpeta = ttk.LabelFrame(main_frame, text="1. Seleccionar Carpeta", padding=10)
        frame_carpeta.grid(row=1, column=0, columnspan=3, sticky="ew", pady=5)
        frame_carpeta.columnconfigure(1, weight=1)

        ttk.Label(frame_carpeta, text="Carpeta:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame_carpeta, textvariable=self.carpeta_seleccionada).grid(
            row=0, column=1, sticky="ew", padx=5
        )
        ttk.Button(frame_carpeta, text="Buscar…", command=self.seleccionar_carpeta).grid(
            row=0, column=2
        )

        # -------- Opciones --------
        frame_opciones = ttk.LabelFrame(main_frame, text="2. Opciones", padding=10)
        frame_opciones.grid(row=2, column=0, columnspan=3, sticky="ew", pady=5)

        ttk.Label(frame_opciones, text="Prefijo:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame_opciones, textvariable=self.prefijo, width=15).grid(row=0, column=1)

        ttk.Label(frame_opciones, text="Inicio:").grid(row=0, column=2, sticky="w", padx=5)
        ttk.Spinbox(frame_opciones, from_=1, to=9999, textvariable=self.contador_inicial, width=8).grid(row=0, column=3)

        ttk.Label(frame_opciones, text="Dígitos:").grid(row=0, column=4, sticky="w", padx=5)
        ttk.Spinbox(frame_opciones, from_=1, to=6, textvariable=self.digitos, width=8).grid(row=0, column=5)

        ttk.Separator(frame_opciones).grid(row=1, column=0, columnspan=6, sticky="ew", pady=10)

        ttk.Label(frame_opciones, text="Extensiones:").grid(row=2, column=0, columnspan=6, sticky="w")

        row, col = 3, 0
        for i, (ext, var) in enumerate(self.extensiones.items()):
            ttk.Checkbutton(frame_opciones, text=ext, variable=var).grid(row=row, column=col, sticky="w", padx=10)
            col += 1
            if col == 4:
                col = 0
                row += 1

        ttk.Button(frame_opciones, text="Todas", command=self.seleccionar_todas_ext).grid(row=row+1, column=0, pady=5)
        ttk.Button(frame_opciones, text="Ninguna", command=self.deseleccionar_todas_ext).grid(row=row+1, column=1, pady=5)

        # -------- Vista previa --------
        frame_preview = ttk.LabelFrame(main_frame, text="3. Vista previa", padding=10)
        frame_preview.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=5)
        frame_preview.columnconfigure(0, weight=1)
        frame_preview.rowconfigure(0, weight=1)

        self.texto_vista_previa = scrolledtext.ScrolledText(frame_preview, height=12)
        self.texto_vista_previa.grid(sticky="nsew")

        frame_btn = ttk.Frame(frame_preview)
        frame_btn.grid(pady=10)

        ttk.Button(frame_btn, text="Actualizar", command=self.actualizar_vista_previa).pack(side="left", padx=5)
        self.btn_renombrar = ttk.Button(
            frame_btn,
            text="Renombrar",
            command=self.renombrar_imagenes,
            state="disabled"
        )
        self.btn_renombrar.pack(side="left")

        self.barra_estado = ttk.Label(main_frame, relief="sunken", anchor="w")
        self.barra_estado.grid(row=4, column=0, columnspan=3, sticky="ew", pady=5)

    # ================= Lógica =================

    def seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory()
        if carpeta:
            self.carpeta_seleccionada.set(carpeta)
            self.actualizar_vista_previa()

    def seleccionar_todas_ext(self):
        for v in self.extensiones.values():
            v.set(True)

    def deseleccionar_todas_ext(self):
        for v in self.extensiones.values():
            v.set(False)

    def obtener_imagenes(self):
        carpeta = Path(self.carpeta_seleccionada.get())
        if not carpeta.is_dir():
            return []

        exts = [e for e, v in self.extensiones.items() if v.get()]
        return sorted(
            [f for f in carpeta.iterdir() if f.is_file() and f.suffix.lower() in exts],
            key=lambda x: x.name.lower()
        )

    def actualizar_vista_previa(self):
        self.texto_vista_previa.delete(1.0, tk.END)
        self.btn_renombrar.config(state="disabled")

        if not self.prefijo.get().strip():
            self.texto_vista_previa.insert(tk.END, "⚠️ El prefijo no puede estar vacío.")
            return

        imagenes = self.obtener_imagenes()
        if not imagenes:
            self.texto_vista_previa.insert(tk.END, "No se encontraron imágenes.")
            return

        contador = self.contador_inicial.get()
        self.texto_vista_previa.insert(tk.END, f"{len(imagenes)} imágenes encontradas\n\n")

        for i, img in enumerate(imagenes, 1):
            nuevo_nombre = f"{self.prefijo.get()}_{contador:0{self.digitos.get()}}{img.suffix}"
            self.texto_vista_previa.insert(
                tk.END,
                f"{i:3}. {img.name:40} → {nuevo_nombre}\n"
            )
            contador += 1

        self.btn_renombrar.config(state="normal")
        self.barra_estado.config(text=f"{len(imagenes)} imágenes listas")

    def renombrar_imagenes(self):
        imagenes = self.obtener_imagenes()
        if not imagenes:
            return

        if not messagebox.askyesno("Confirmar", f"¿Renombrar {len(imagenes)} imágenes?"):
            return

        carpeta = Path(self.carpeta_seleccionada.get())
        contador = self.contador_inicial.get()
        cambios = []

        for img in imagenes:
            nuevo = carpeta / f"{self.prefijo.get()}_{contador:0{self.digitos.get()}}{img.suffix}"
            i = 1
            while nuevo.exists():
                nuevo = carpeta / f"{self.prefijo.get()}_{contador:0{self.digitos.get()}}_{i}{img.suffix}"
                i += 1

            img.rename(nuevo)
            cambios.append((img.name, nuevo.name))
            contador += 1

        self.guardar_log(cambios, carpeta)
        messagebox.showinfo("Listo", "Renombrado completado.")
        self.actualizar_vista_previa()

    def guardar_log(self, cambios, carpeta):
        ruta = carpeta / f"log_renombrado_{datetime.now():%Y%m%d_%H%M%S}.txt"
        with open(ruta, "w", encoding="utf-8") as f:
            for a, b in cambios:
                f.write(f"{a} → {b}\n")

        if messagebox.askyesno("Log", "¿Abrir archivo de log?"):
            if os.name == "nt":
                os.startfile(ruta)
            else:
                subprocess.call(["xdg-open", str(ruta)])


def main():
    root = tk.Tk()
    RenombradorImagenesGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
