import tkinter as tk
import math
import random

# ==========================================
# HIER DEINEN BRIEF ANPASSEN
# ==========================================
FENSTER_TITEL = "Du hast Post!"
UEBERSCHRIFT = "Hallo!"
NACHRICHT = (
    "Ich wollte dir einfach mal auf eine etwas andere Art\n"
    "eine kleine Nachricht schicken.\n\n"
    "Hier kannst du deinen eigenen Text reinschreiben –\n"
    "so viele Zeilen wie du möchtest.\n\n"
    "Ich hoffe, du hast einen richtig schönen Tag!"
)
ABSENDER = "Liebe Grüße,\nFamilie Zielinski, Kroll und Abilov"
# ==========================================


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    return t * t * (3 - 2 * t)


class LauraLennart:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(FENSTER_TITEL)
        self.root.resizable(False, False)

        self.W = 720
        self.H = 540
        self.canvas = tk.Canvas(
            root, width=self.W, height=self.H, highlightthickness=0, bg="#87CEEB"
        )
        self.canvas.pack()

        # Briefumschlag-Geometrie (Mitte)
        self.CX = self.W // 2
        self.CY = 325
        self.EW = 240
        self.EH = 150
        self.x0 = self.CX - self.EW // 2
        self.x1 = self.CX + self.EW // 2
        self.y0 = self.CY - self.EH // 2
        self.y1 = self.CY + self.EH // 2

        # Papier-Start- und Endkoordinaten
        self.paper_start = (self.x0 + 16, self.y0 + 16, self.x1 - 16, self.y1 - 10)
        self.paper_lifted = (
            self.x0 + 16,
            self.y0 + 16 - 150,
            self.x1 - 16,
            self.y1 - 10 - 150,
        )
        self.paper_full = (110, 48, 610, 492)

        # Animationszustand
        self.state = "IDLE"  # IDLE -> OPENING_FLAP -> SLIDING_OUT -> EXPANDING -> OPEN
        self.idle_phase = 0.0
        self.current_offset = 0.0
        self.start_offset = 0.0
        self.anim_t = 0.0
        self.flap_lowered = False
        self.clouds = []

        self._draw_background()
        self._draw_envelope()
        self._draw_letter_content()
        self._bind_events()

        self._tick()

    def _draw_background(self):
        c = self.canvas
        # Himmel (zweifarbig für weichen Horizont)
        c.create_rectangle(0, 0, self.W, 220, fill="#7EC8E3", outline="")
        c.create_rectangle(0, 220, self.W, 350, fill="#B3E5FC", outline="")

        # Sonne
        c.create_oval(572, 32, 668, 128, fill="#FFF3B0", outline="")
        c.create_oval(586, 46, 654, 114, fill="#FFE066", outline="")

        # Ziehende Wolken
        cloud_specs = [
            (110, 85, 1.0, 0.35),
            (370, 65, 0.85, 0.22),
            (540, 145, 0.7, 0.18),
        ]
        for cx, cy, scale, speed in cloud_specs:
            parts = [
                c.create_oval(
                    cx - 45 * scale, cy - 18 * scale, cx + 10 * scale, cy + 20 * scale,
                    fill="#FFFFFF", outline=""
                ),
                c.create_oval(
                    cx - 20 * scale, cy - 30 * scale, cx + 35 * scale, cy + 18 * scale,
                    fill="#FFFFFF", outline=""
                ),
                c.create_oval(
                    cx + 5 * scale, cy - 15 * scale, cx + 55 * scale, cy + 20 * scale,
                    fill="#FFFFFF", outline=""
                ),
            ]
            self.clouds.append({"parts": parts, "speed": speed})

        # Sanfte grüne Hügel (Wiese)
        c.create_oval(-120, 265, 520, 620, fill="#6CC04A", outline="")
        c.create_oval(230, 250, 890, 640, fill="#5CB83B", outline="")
        c.create_rectangle(0, 345, self.W, self.H, fill="#4FA832", outline="")

        # Grashalme & kleine Blumen (fester Seed für ausgewogenes Bild)
        rng = random.Random(42)
        for _ in range(45):
            gx = rng.randint(15, self.W - 15)
            gy = rng.randint(355, self.H - 12)
            c.create_line(gx, gy, gx - 4, gy - 11, fill="#3D8B24", width=2)
            c.create_line(gx, gy, gx + 4, gy - 10, fill="#3D8B24", width=2)

        flower_colors = ["#FFFFFF", "#FFE066", "#FF9EBB", "#D8B4FE"]
        for _ in range(28):
            fx = rng.randint(20, self.W - 20)
            fy = rng.randint(360, self.H - 18)
            # Bereich direkt unter dem Umschlag etwas freihalten
            if 220 < fx < 500 and 385 < fy < 445:
                continue
            col = rng.choice(flower_colors)
            c.create_oval(fx - 5, fy - 5, fx + 5, fy + 5, fill=col, outline="")
            c.create_oval(fx - 2, fy - 2, fx + 2, fy + 2, fill="#F59E0B", outline="")

    def _draw_envelope(self):
        c = self.canvas
        x0, y0, x1, y1 = self.x0, self.y0, self.x1, self.y1
        cx, cy = self.CX, self.CY

        # Schatten auf der Wiese
        self.shadow = c.create_oval(
            x0 + 18, y1 + 18, x1 - 18, y1 + 36, fill="#3B8224", outline=""
        )

        # Rückseite des Umschlags
        self.env_back = c.create_rectangle(
            x0, y0, x1, y1, fill="#E8D7BC", outline="#CBB592", width=2,
            tags=("brief_click",)
        )

        # Das Blatt Papier (zunächst unsichtbar im Umschlag)
        self.paper = c.create_rectangle(
            *self.paper_start, fill="#FFFDF7", outline="#DDD2BE", width=2,
            state="hidden"
        )

        # Vordere Umschlag-Klappen (Tasche)
        self.env_left = c.create_polygon(
            x0, y0, cx, cy, x0, y1, fill="#F6EBDA", outline="#D4C0A1", width=1.5,
            tags=("brief_click",)
        )
        self.env_right = c.create_polygon(
            x1, y0, cx, cy, x1, y1, fill="#F2E4CE", outline="#D4C0A1", width=1.5,
            tags=("brief_click",)
        )
        self.env_bottom = c.create_polygon(
            x0, y1, cx, cy - 12, x1, y1, fill="#FAF2E4", outline="#D4C0A1", width=1.5,
            tags=("brief_click",)
        )

        # Obere Klappe (Deckel)
        self.env_flap = c.create_polygon(
            x0, y0, x1, y0, cx, y0 + 85, fill="#FDF7EC", outline="#D4C0A1", width=1.5,
            tags=("brief_click",)
        )

        # Rotes Wachssiegel mit Herz
        sy = y0 + 85
        self.seal_outer = c.create_oval(
            cx - 17, sy - 17, cx + 17, sy + 17, fill="#C0392B", outline="#922B21", width=2,
            tags=("brief_click", "seal")
        )
        self.seal_inner = c.create_oval(
            cx - 12, sy - 12, cx + 12, sy + 12, fill="#D94336", outline="#B03A2E", width=1,
            tags=("brief_click", "seal")
        )
        self.seal_heart = c.create_text(
            cx, sy, text="♥", fill="#FFF5F5", font=("Georgia", 12, "bold"),
            tags=("brief_click", "seal")
        )

        # Hinweis-Text
        self.hint_text = c.create_text(
            cx, y1 + 58,
            text="Klick auf den Brief, um ihn zu öffnen",
            fill="#FFFFFF",
            font=("Georgia", 12, "bold"),
        )

    def _draw_letter_content(self):
        c = self.canvas
        px0, py0, px1, py1 = self.paper_full

        # Dezenter Innenrahmen auf dem Briefpapier
        self.paper_border = c.create_rectangle(
            px0 + 14, py0 + 14, px1 - 14, py1 - 14,
            outline="#E6DAC6", width=1.5, state="hidden", tags=("letter_content",)
        )

        # Überschrift
        self.text_title = c.create_text(
            self.CX, py0 + 52,
            text=UEBERSCHRIFT,
            fill="#4A3728",
            font=("Georgia", 20, "bold"),
            state="hidden",
            tags=("letter_content",),
        )

        # Trennlinie unter der Überschrift
        self.title_line = c.create_line(
            self.CX - 90, py0 + 78, self.CX + 90, py0 + 78,
            fill="#D8C8AE", width=1.5, state="hidden", tags=("letter_content",)
        )

        # Haupttext
        self.text_body = c.create_text(
            self.CX, py0 + 105,
            text=NACHRICHT,
            fill="#3B2F2F",
            font=("Georgia", 13),
            width=430,
            anchor="n",
            justify="center",
            state="hidden",
            tags=("letter_content",),
        )

        # Absender unten rechts
        self.text_sender = c.create_text(
            px1 - 45, py1 - 65,
            text=ABSENDER,
            fill="#5C4433",
            font=("Georgia", 13, "italic"),
            anchor="se",
            justify="right",
            state="hidden",
            tags=("letter_content",),
        )

        # Schließen-Link unten mittig
        self.close_btn = c.create_text(
            self.CX, py1 - 28,
            text="",
            fill="#9A8568",
            font=("Georgia", 10, "underline"),
            state="hidden",
            tags=("letter_content", "close_btn"),
        )

    def _bind_events(self):
        self.canvas.tag_bind("brief_click", "<Button-1>", self._on_envelope_click)
        self.canvas.tag_bind("brief_click", "<Enter>", self._on_envelope_enter)
        self.canvas.tag_bind("brief_click", "<Leave>", self._on_leave)

        self.canvas.tag_bind("close_btn", "<Button-1>", self._on_close_click)
        self.canvas.tag_bind("close_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("close_btn", "<Leave>", self._on_leave)

    def _on_envelope_enter(self, _event):
        if self.state == "IDLE":
            self.canvas.config(cursor="hand2")

    def _on_leave(self, _event):
        self.canvas.config(cursor="")

    def _on_envelope_click(self, _event):
        if self.state != "IDLE":
            return
        self.canvas.config(cursor="")
        self.canvas.itemconfig("seal", state="hidden")
        self.canvas.itemconfig(self.hint_text, state="hidden")
        self.start_offset = self.current_offset
        self.anim_t = 0.0
        self.flap_lowered = False
        self.state = "OPENING_FLAP"

    def _on_close_click(self, _event):
        if self.state != "OPEN":
            return
        c = self.canvas
        c.config(cursor="")
        c.itemconfig("letter_content", state="hidden")
        c.itemconfig(self.paper, state="hidden")
        c.coords(self.paper, *self.paper_start)

        # Ebenen-Reihenfolge zurücksetzen
        c.tag_lower(self.paper, self.env_left)
        c.tag_raise(self.env_flap, self.env_bottom)
        c.tag_raise("seal", self.env_flap)
        c.itemconfig(self.env_flap, fill="#FDF7EC")

        c.itemconfig("seal", state="normal")
        c.itemconfig(self.hint_text, state="normal")

        self.idle_phase = 0.0
        self.current_offset = 0.0
        self.flap_lowered = False
        self._update_envelope_coords(0.0, 0.0)
        self.state = "IDLE"

    def _update_envelope_coords(self, offset_y: float, flap_progress: float):
        c = self.canvas
        x0, x1 = self.x0, self.x1
        y0 = self.y0 + offset_y
        y1 = self.y1 + offset_y
        cx = self.CX
        cy = self.CY + offset_y

        # Schatten passt sich leicht an die Schwebehöhe an
        shrink = -offset_y * 0.8
        c.coords(
            self.shadow,
            x0 + 18 + shrink, self.y1 + 18,
            x1 - 18 - shrink, self.y1 + 36,
        )

        c.coords(self.env_back, x0, y0, x1, y1)
        c.coords(self.env_left, x0, y0, cx, cy, x0, y1)
        c.coords(self.env_right, x1, y0, cx, cy, x1, y1)
        c.coords(self.env_bottom, x0, y1, cx, cy - 12, x1, y1)

        # Klappenspitze bewegt sich von y0 + 85 (zu) nach y0 - 85 (offen)
        tip_y = (y0 + 85) - 170 * ease_in_out(flap_progress)
        c.coords(self.env_flap, x0, y0, x1, y0, cx, tip_y)

        # Siegel bewegt sich im Idle-Zustand mit
        sy = y0 + 85
        c.coords(self.seal_outer, cx - 17, sy - 17, cx + 17, sy + 17)
        c.coords(self.seal_inner, cx - 12, sy - 12, cx + 12, sy + 12)
        c.coords(self.seal_heart, cx, sy)

    def _animate_clouds(self):
        c = self.canvas
        for cloud in self.clouds:
            for item in cloud["parts"]:
                c.move(item, cloud["speed"], 0)
            # Wenn Wolke rechts raus ist, links wieder einfliegen lassen
            bbox = c.bbox(cloud["parts"][0])
            if bbox and bbox[0] > self.W + 60:
                shift = -(self.W + 180)
                for item in cloud["parts"]:
                    c.move(item, shift, 0)

    def _tick(self):
        self._animate_clouds()

        if self.state == "IDLE":
            self.idle_phase += 0.055
            self.current_offset = math.sin(self.idle_phase) * 7.5
            self._update_envelope_coords(self.current_offset, 0.0)

        elif self.state == "OPENING_FLAP":
            self.anim_t = min(1.0, self.anim_t + 0.04)
            # Schwebe-Offset weich auf 0 zurückführen
            self.current_offset = self.start_offset * (1.0 - ease_out_cubic(self.anim_t))
            self._update_envelope_coords(self.current_offset, self.anim_t)

            # Ab der Hälfte liegt die geöffnete Klappe hinter dem Papier
            if self.anim_t >= 0.5 and not self.flap_lowered:
                self.canvas.tag_lower(self.env_flap, self.paper)
                self.canvas.itemconfig(self.env_flap, fill="#DFCCA8")
                self.canvas.itemconfig(self.paper, state="normal")
                self.flap_lowered = True

            if self.anim_t >= 1.0:
                self.anim_t = 0.0
                self.state = "SLIDING_OUT"

        elif self.state == "SLIDING_OUT":
            self.anim_t = min(1.0, self.anim_t + 0.035)
            p = ease_out_cubic(self.anim_t)
            shift_y = -150 * p
            px0, py0, px1, py1 = self.paper_start
            self.canvas.coords(self.paper, px0, py0 + shift_y, px1, py1 + shift_y)

            if self.anim_t >= 1.0:
                self.anim_t = 0.0
                self.canvas.tag_raise(self.paper)
                self.canvas.tag_raise("letter_content")
                self.state = "EXPANDING"

        elif self.state == "EXPANDING":
            self.anim_t = min(1.0, self.anim_t + 0.045)
            p = ease_in_out(self.anim_t)
            coords = [
                a + (b - a) * p
                for a, b in zip(self.paper_lifted, self.paper_full)
            ]
            self.canvas.coords(self.paper, *coords)

            if self.anim_t >= 1.0:
                self.canvas.itemconfig("letter_content", state="normal")
                self.canvas.tag_raise("letter_content")
                self.state = "OPEN"

        self.root.after(16, self._tick)


if __name__ == "__main__":
    root = tk.Tk()
    app = LauraLennart(root)
    root.mainloop()