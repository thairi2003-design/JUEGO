import tkinter as tk
from tkinter import messagebox
import random
from PIL import Image, ImageTk
import os
import sys  # Agregado para resource_path


def resource_path(relative_path):
    """ Obtiene la ruta absoluta a los archivos (funciona en .py y .exe) """
    try:
        # Para el .exe (PyInstaller)
        base_path = sys._MEIPASS
    except Exception:
        # Para el .py normal
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class JuegoFlores(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jardín Matemático")
        self.geometry("900x650")
        self.minsize(800, 600)
        self.resizable(True, True)

        # Variables del juego
        self.puntos = 0
        self.intentos = 0
        self.vidas = 3
        self.nivel = 1
        self.ultimas_operaciones = []

        # Fondo
        self.bg_orig = None
        fname = resource_path("jardin.png")
        if os.path.isfile(fname):
            try:
                self.bg_orig = Image.open(fname).convert("RGBA")
            except Exception:
                self.bg_orig = None

        # Cargar imágenes
        self.flower_orig = {}
        for name, fname in (
            ("girasol", "girasol.png"),
            ("rosada", "flor_rosada.png"),
            ("mariposa", "mariposa.png"),
            ("flor", "flor.png"),
            ("orquidea", "orquidea.png"),
            ("mariquita", "mariquita.png"),
        ):
            full_path = resource_path(fname)
            if os.path.isfile(full_path):
                try:
                    self.flower_orig[name] = Image.open(full_path).convert("RGBA")
                except Exception:
                    self.flower_orig[name] = None
            else:
                self.flower_orig[name] = None

        # Canvas
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.bg_id = None
        self.bg_tk = None
        self.flower_tk = {k: None for k in self.flower_orig}
        self.flower_tk_valores = {k: None for k in self.flower_orig}
        self.op_items = []
        self.valor_items = []
        self.title_id = None
        self.incorrecta_id = None

        # Widgets
        self.entry = tk.Entry(self, font=("Arial", 16), justify="center")
        self.btn_verificar = tk.Button(self, text="Verificar", font=("Arial", 12), command=self.verificar)
        self.btn_nueva = tk.Button(self, text="Nueva Operación", font=("Arial", 12), command=self.nueva_operacion)
        self.label_puntos = tk.Label(self, text=f"Puntos: {self.puntos}", font=("Arial", 12))
        self.label_vidas = tk.Label(self, text=f"Vidas: {'❤️'*self.vidas}", font=("Arial", 12), fg="red")

        # Posiciones
        self.entry_window = self.canvas.create_window(450, 360, window=self.entry, width=300, height=34)
        self.btn_ver_window = self.canvas.create_window(450, 410, window=self.btn_verificar, width=140, height=36)
        self.points_window = self.canvas.create_window(450, 460, window=self.label_puntos)
        self.vidas_window = self.canvas.create_window(450, 490, window=self.label_vidas)
        self.btn_nueva_window = self.canvas.create_window(450, 530, window=self.btn_nueva, width=180, height=36)

        # Valores iniciales
        self.valor_flores = {"girasol": 3, "rosada": 5}

        self.bind("<Configure>", self._on_resize)
        self.nueva_operacion()

    # ------------------------------------------------------------
    def _on_resize(self, event):
        if event.width < 100 or event.height < 100:
            return

        # Fondo
        if self.bg_orig:
            resample = getattr(Image, "Resampling", Image).LANCZOS
            bg_resized = self.bg_orig.resize((event.width, event.height), resample)
            self.bg_tk = ImageTk.PhotoImage(bg_resized)
            if self.bg_id is None:
                self.bg_id = self.canvas.create_image(0, 0, image=self.bg_tk, anchor="nw")
                self.canvas.lower(self.bg_id)
            else:
                self.canvas.itemconfig(self.bg_id, image=self.bg_tk)
        else:
            self.canvas.configure(bg="#dff6ff")

        # Redimensionar imágenes
        resample = getattr(Image, "Resampling", Image).LANCZOS
        size_op = 95
        size_val = 55

        for name, orig in self.flower_orig.items():
            if orig:
                self.flower_tk[name] = ImageTk.PhotoImage(orig.resize((size_op, size_op), resample))
                self.flower_tk_valores[name] = ImageTk.PhotoImage(orig.resize((size_val, size_val), resample))
            else:
                self.flower_tk[name] = None
                self.flower_tk_valores[name] = None

        self.draw_title()
        self.draw_valores()
        self.draw_operation()

        # Reubicar widgets
        cx = event.width // 2
        self.canvas.coords(self.entry_window, cx, int(event.height * 0.55))
        self.canvas.coords(self.btn_ver_window, cx, int(event.height * 0.63))
        self.canvas.coords(self.points_window, cx, int(event.height * 0.70))
        self.canvas.coords(self.vidas_window, cx, int(event.height * 0.74))
        self.canvas.coords(self.btn_nueva_window, cx, int(event.height * 0.82))

    # ------------------------------------------------------------
    def draw_title(self):
        if self.title_id:
            self.canvas.delete(self.title_id)
        w = self.canvas.winfo_width() or 900
        texto = f"Jardín Matemático - Nivel {self.nivel}"
        self.title_id = self.canvas.create_text(
            w // 2, 50, text=texto, font=("Arial", 28, "bold"), fill="darkgreen"
        )

    # ------------------------------------------------------------
    def draw_valores(self):
        for cid in self.valor_items:
            self.canvas.delete(cid)
        self.valor_items = []

        w = self.canvas.winfo_width() or 900
        y = 80

        # Girasol
        if self.flower_tk_valores.get("girasol"):
            id1 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["girasol"], anchor="center")
        else:
            id1 = self.canvas.create_text(w - 90, y, text="🌻", font=("Arial", 20))
        id2 = self.canvas.create_text(w - 40, y, text="=3", font=("Arial", 14, "bold"))
        self.valor_items.extend([id1, id2])

        # Rosa
        y += 60
        if self.flower_tk_valores.get("rosada"):
            id3 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["rosada"], anchor="center")
        else:
            id3 = self.canvas.create_text(w - 90, y, text="🌸", font=("Arial", 20))
        id4 = self.canvas.create_text(w - 40, y, text="=5", font=("Arial", 14, "bold"))
        self.valor_items.extend([id3, id4])

        # Mariposa
        if self.nivel >= 2:
            y += 60
            if self.flower_tk_valores.get("mariposa"):
                id5 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["mariposa"], anchor="center")
            else:
                id5 = self.canvas.create_text(w - 90, y, text="🦋", font=("Arial", 20))
            id6 = self.canvas.create_text(w - 40, y, text="=4", font=("Arial", 14, "bold"))
            self.valor_items.extend([id5, id6])

        # Flor nivel 3
        if self.nivel >= 3:
            y += 60
            if self.flower_tk_valores.get("flor"):
                id7 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["flor"], anchor="center")
            else:
                id7 = self.canvas.create_text(w - 90, y, text="🌺", font=("Arial", 20))
            id8 = self.canvas.create_text(w - 40, y, text="=10", font=("Arial", 14, "bold"))
            self.valor_items.extend([id7, id8])

        # Nivel 4: orquídea y mariquita
        if self.nivel >= 4:
            y += 60
            if self.flower_tk_valores.get("orquidea"):
                id9 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["orquidea"], anchor="center")
            else:
                id9 = self.canvas.create_text(w - 90, y, text="🏵️", font=("Arial", 20))
            id10 = self.canvas.create_text(w - 40, y, text="=15", font=("Arial", 14, "bold"))
            self.valor_items.extend([id9, id10])

            y += 60
            if self.flower_tk_valores.get("mariquita"):
                id11 = self.canvas.create_image(w - 90, y, image=self.flower_tk_valores["mariquita"], anchor="center")
            else:
                id11 = self.canvas.create_text(w - 90, y, text="🐞", font=("Arial", 20))
            id12 = self.canvas.create_text(w - 40, y, text="=7", font=("Arial", 14, "bold"))
            self.valor_items.extend([id11, id12])

    # ------------------------------------------------------------
    #   NUEVA OPERACIÓN
    # ------------------------------------------------------------
    def nueva_operacion(self):
        self.intentos += 1

        if self.nivel == 1:
            flores = ["girasol", "rosada"]
            signos = ["+", "-"]
            longitud = random.randint(2, 3)

        elif self.nivel == 2:
            flores = ["girasol", "rosada", "mariposa"]
            self.valor_flores["mariposa"] = 4
            signos = ["+", "-", "*"]
            longitud = random.randint(2, 4)

        elif self.nivel == 3:
            flores = ["girasol", "rosada", "mariposa", "flor"]
            self.valor_flores.update({"mariposa": 4, "flor": 10})
            signos = ["+", "-", "*"]
            longitud = random.randint(3, 5)

        elif self.nivel == 4:
            flores = ["girasol", "rosada", "mariposa", "flor", "orquidea", "mariquita"]
            self.valor_flores.update({
                "mariposa": 4, "flor": 10,
                "orquidea": 15, "mariquita": 7
            })
            signos = ["+", "-", "*", "/"]
            longitud = random.randint(4, 6)

        # Generar expresión sin repetir
        while True:
            oper_list = []
            for i in range(longitud):
                oper_list.append(random.choice(flores))
                if i < longitud - 1:
                    oper_list.append(random.choice(signos))
            expr = "".join(oper_list)
            if expr not in self.ultimas_operaciones:
                break

        self.oper_list = oper_list
        self.ultimas_operaciones.append(expr)
        if len(self.ultimas_operaciones) > 5:
            self.ultimas_operaciones.pop(0)

        # Evaluar expresión
        expr_eval = ""
        for it in self.oper_list:
            if it in flores:
                expr_eval += str(self.valor_flores[it])
            else:
                expr_eval += it

        try:
            self.resultado = eval(expr_eval)
        except ZeroDivisionError:
            return self.nueva_operacion()
        except Exception:
            self.resultado = 0

        self.draw_operation()
        self.entry.delete(0, tk.END)

    # ------------------------------------------------------------
    #   DIBUJAR OPERACIÓN (CON PARÉNTESIS PARA ÷)
    # ------------------------------------------------------------
    def draw_operation(self):
        # borrar lo anterior
        for cid in self.op_items:
            try:
                self.canvas.delete(cid)
            except Exception:
                pass
        self.op_items = []

        # ---- Construir operación mostrada ----
        operacion_mostrada = []
        i = 0
        while i < len(self.oper_list):
            if i + 2 < len(self.oper_list) and self.oper_list[i + 1] == "/":
                operacion_mostrada.extend(["(", self.oper_list[i], "/", self.oper_list[i + 2], ")"])
                i += 3
            else:
                operacion_mostrada.append(self.oper_list[i])
                i += 1

        # ---- Dibujar ----
        w = self.canvas.winfo_width() or 900
        y = 200
        x = w // 2 - 150

        spacing = 130
        small_space = 70

        if self.nivel == 3:
            x -= 100
        if self.nivel == 4:
            x -= 160

        for item in operacion_mostrada:

            if item in self.flower_tk and self.flower_tk[item]:
                img = self.flower_tk[item]
                cid = self.canvas.create_image(x, y, image=img, anchor="center")
                x += 60

            elif item in self.flower_tk:
                cid = self.canvas.create_text(x, y, text="🌼", font=("Arial", 37))
                x += spacing

            else:
                if item == "/":
                    texto = "÷"
                else:
                    texto = str(item)
                cid = self.canvas.create_text(x, y, text=texto, font=("Arial", 28))
                x += small_space 
                
            self.op_items.append(cid)

        # Signo igual
        cid_eq = self.canvas.create_text(x + 4, y + 4, text="=", font=("Arial", 28))
        self.op_items.append(cid_eq)

    # ------------------------------------------------------------
    #   VERIFICAR RESPUESTA
    # ------------------------------------------------------------
    def verificar(self, x=None, y=None):
        try:
            respuesta = float(self.entry.get())
        except Exception:
            messagebox.showwarning("Atención", "Por favor escribe un número válido")
            return

        if round(respuesta, 2) == round(self.resultado, 2):
            self.puntos += 2
            self.label_puntos.config(text=f"Puntos: {self.puntos}")

            if self.puntos == 10 and os.path.isfile(resource_path("nivel2.png")):
                self.nivel = 2
                self.mostrar_nivel("nivel2.png")
                return
            if self.puntos == 20 and os.path.isfile(resource_path("nivel3.png")):
                self.nivel = 3
                self.mostrar_nivel("nivel3.png")
                return
            if self.puntos == 30 and os.path.isfile(resource_path("nivel4.png")):
                self.nivel = 4
                self.mostrar_nivel("nivel4.png")
                return
            if self.puntos >= 40 and os.path.isfile(resource_path("campeon.png")):
                self.mostrar_nivel("campeon.png", reiniciar=True)
                return

            # Imagen correcta
            if os.path.isfile(resource_path("correcta.png")):
                try:
                    img_correcta = Image.open(resource_path("correcta.png")).convert("RGBA").resize((350, 350))
                    tk_img = ImageTk.PhotoImage(img_correcta)
                    self.canvas.image_correcta = tk_img
                    cx = self.canvas.winfo_width() // 2 + 350
                    cy = self.canvas.winfo_height() // 2
                    cid = self.canvas.create_image(cx, cy, image=tk_img, anchor="center")
                    self.canvas.lift(cid)
                    self.after(3000, lambda: self.canvas.delete(cid))
                except Exception:
                    pass

            self.after(3000, self.nueva_operacion)

        else:
            # Incorrecto
            self.vidas -= 1
            self.label_vidas.config(text=f"Vidas: {'❤️'*self.vidas}")

            # Sonido
            try:
                import winsound
                winsound.Beep(400, 300)
            except Exception:
                pass

            # Imagen incorrecto
            if os.path.isfile(resource_path("incorrecto.png")):
                try:
                    img_incorrecta = Image.open(resource_path("incorrecto.png")).convert("RGBA").resize((350, 350))
                    tk_img_inc = ImageTk.PhotoImage(img_incorrecta)
                    self.canvas.image_incorrecta = tk_img_inc

                    cx = self.canvas.winfo_width() // 2 + 350
                    cy = self.canvas.winfo_height() // 2

                    if getattr(self, "incorrecta_id", None):
                        try:
                            self.canvas.delete(self.incorrecta_id)
                        except Exception:
                            pass

                    self.incorrecta_id = self.canvas.create_image(cx, cy, image=tk_img_inc, anchor="center")
                    self.canvas.lift(self.incorrecta_id)

                    if self.vidas > 0:
                        self.after(3000, lambda: (self.canvas.delete(self.incorrecta_id), self.nueva_operacion()))
                    else:
                        self.after(3000, lambda: (self.canvas.delete(self.incorrecta_id), self.reiniciar_juego()))
                except Exception:
                    if self.vidas > 0:
                        self.nueva_operacion()
                    else:
                        self.reiniciar_juego()
            else:
                if self.vidas > 0:
                    self.nueva_operacion()
                else:
                    messagebox.showinfo("Fin del juego", "Te quedaste sin vidas 😢")
                    self.reiniciar_juego()

    # ------------------------------------------------------------
    def mostrar_nivel(self, archivo, reiniciar=False):
        self.draw_title()
        self.draw_valores()
        full_path = resource_path(archivo)
        try:
            img = Image.open(full_path).convert("RGBA").resize((370, 370))
            tk_img = ImageTk.PhotoImage(img)
            self.canvas.img_nivel = tk_img
            cx = self.canvas.winfo_width() // 2
            cy = self.canvas.winfo_height() // 2 - 145
            cid = self.canvas.create_image(cx, cy, image=tk_img, anchor="center")
            self.canvas.lift(cid)
            self.after(4000, lambda: self.canvas.delete(cid))
        except Exception:
            pass

        if reiniciar:
            self.after(4000, self.reiniciar_juego)
        else:
            self.after(4000, self.nueva_operacion)

    # ------------------------------------------------------------
    def reiniciar_juego(self):
        self.puntos = 0
        self.intentos = 0
        self.vidas = 3
        self.nivel = 1
        self.label_puntos.config(text=f"Puntos: {self.puntos}")
        self.label_vidas.config(text=f"Vidas: {'❤️'*self.vidas}")
        self.ultimas_operaciones.clear()
        self.draw_title()
        self.draw_valores()
        self.nueva_operacion()
        self.entry.delete(0, tk.END)


# ------------------------------------------------------------
if __name__ == "__main__":
    app = JuegoFlores()
    app.mainloop()