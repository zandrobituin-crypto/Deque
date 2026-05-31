import tkinter as tk
from logic import DequeLogic
from controls import AnimationControls


class DequeVisualizerUI:

    def __init__(self, root):
        self.root = root
        self.logic = DequeLogic()
        self.controls = AnimationControls(self)

        self.mode = tk.StringVar(value="DEQUE")

        # --- ANIMATION ENGINE TRACKING STATES ---
        self.current_positions = {}  # Maps item unique identifier to its current (x, y) on canvas
        self.target_positions = {}  # Maps item unique identifier to its target (x, y)
        self.item_registry = []  # List of tuples: (unique_id, value_string) tracking active items
        self.id_counter = 0  # Counter to uniquely identify blocks
        self.animating = False  # Flag to prevent concurrent animation loops
        self.animation_speed_ms = 16  # Target ~60 FPS update frames (~16.6ms)
        self.slide_step_ratio = 0.15  # Determines smooth sliding responsiveness

        self.setup_ui()

    # ==========================================
    # UI SETUP (SCALED UP FONTS AND COMPONENT SIZES)
    # ==========================================

    def setup_ui(self):
        title = tk.Label(
            self.root,
            text="Double-Ended Queue (Deque) Visualization System",
            font=("Arial", 26, "bold"),  # Increased font size
            bg="#1e1e1e",
            fg="white"
        )
        title.pack(pady=15)

        # REQUIREMENT TOGGLE (MODE SELECTOR)
        toggle_frame = tk.LabelFrame(
            self.root,
            text=" Select Behavior Mode ",
            font=("Arial", 14, "bold"),  # Increased font size
            bg="#1e1e1e",
            fg="#00FFFF",
            padx=20,
            pady=10
        )
        toggle_frame.pack(pady=5)

        modes = [("DEQUE (Standard)", "DEQUE"), ("STACK (LIFO)", "STACK"), ("QUEUE (FIFO)", "QUEUE")]
        for text, mode_val in modes:
            rb = tk.Radiobutton(
                toggle_frame,
                text=text,
                variable=self.mode,
                value=mode_val,
                command=self.on_mode_change,
                bg="#1e1e1e",
                fg="white",
                selectcolor="#2b2b2b",
                font=("Arial", 13, "bold"),  # Increased font size
                activebackground="#1e1e1e",
                activeforeground="white"
            )
            rb.pack(side=tk.LEFT, padx=20)

        # CANVAS (WIDENED & HEIGHT INCREASED FOR LARGER BOXES)
        self.canvas = tk.Canvas(
            self.root,
            width=1180,  # Maximized layout room
            height=360,  # Expanded height boundary
            bg="#2b2b2b",
            highlightthickness=0
        )
        self.canvas.pack(pady=15)

        # CONTROLS FRAME (INPUT + DYNAMIC BUTTONS)
        self.controls_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.controls_frame.pack(pady=5)

        # INPUT BOX (BIGGER AND BOLDER)
        self.input_entry = tk.Entry(
            self.controls_frame,
            font=("Arial", 18, "bold"),  # Scaled up text sizing
            width=8,
            justify="center"
        )
        self.input_entry.grid(row=0, column=0, padx=15)

        # Dynamic Button Sub-Frame inside control frame
        self.op_buttons_frame = tk.Frame(self.controls_frame, bg="#1e1e1e")
        self.op_buttons_frame.grid(row=0, column=1, padx=5)

        self.refresh_operation_buttons()

        # ANIMATION CONTROLS (Start, Pause, Step, Reset)
        animation_frame = tk.Frame(self.root, bg="#1e1e1e")
        animation_frame.pack(pady=20)

        controls = [
            ("Start", self.controls.start),
            ("Pause", self.controls.pause),
            ("Step", self.controls.step),
            ("Reset", self.controls.reset)
        ]

        col = 0
        for text, command in controls:
            btn = tk.Button(
                animation_frame,
                text=text,
                command=command,
                bg="#2196F3",
                fg="white",
                font=("Arial", 14, "bold"),  # Scaled up button fonts
                width=10,
                pady=4
            )
            btn.grid(row=0, column=col, padx=10)
            col += 1

        # SPEED SLIDER
        speed_label = tk.Label(
            animation_frame,
            text="Auto Interval (ms):",
            bg="#1e1e1e",
            fg="white",
            font=("Arial", 13, "bold")  # Made text bolder
        )
        speed_label.grid(row=0, column=col, padx=(15, 5))
        col += 1

        self.speed_slider = tk.Scale(
            animation_frame,
            from_=500,  # Given more tracking time for large animations to complete
            to=2000,
            orient=tk.HORIZONTAL,
            bg="#1e1e1e",
            fg="white",
            highlightthickness=0,
            length=180,
            font=("Arial", 10, "bold")
        )
        self.speed_slider.set(1100)
        self.speed_slider.grid(row=0, column=col)

        # STATUS LABEL
        self.status_label = tk.Label(
            self.root,
            text="Ready",
            font=("Arial", 16, "italic", "bold"),  # Expanded for room visibility
            bg="#1e1e1e",
            fg="#A0A0A0"
        )
        self.status_label.pack(pady=10)

        self.sync_and_animate()

    # ==========================================
    # INPUT & MODE TOGGLE HANDLERS
    # ==========================================

    def get_input_value(self):
        value = self.input_entry.get()
        self.input_entry.delete(0, tk.END)
        return value if value != "" else None

    def on_mode_change(self):
        self.status_label.config(text=f"Switched to {self.mode.get()} Mode.")
        self.refresh_operation_buttons()
        self.sync_and_animate()

    def refresh_operation_buttons(self):
        for widget in self.op_buttons_frame.winfo_children():
            widget.destroy()

        current_mode = self.mode.get()

        if current_mode == "STACK":
            buttons_config = [
                ("Push (Rear)", self.stack_push, "#E91E63"),
                ("Pop (Rear)", self.stack_pop, "#9C27B0")
            ]
        elif current_mode == "QUEUE":
            buttons_config = [
                ("Enqueue (Rear)", self.queue_enqueue, "#FF9800"),
                ("Dequeue (Front)", self.queue_dequeue, "#FF5722")
            ]
        else:  # DEQUE
            buttons_config = [
                ("Insert Front", self.insert_front, "#4CAF50"),
                ("Insert Rear", self.insert_rear, "#4CAF50"),
                ("Remove Front", self.remove_front, "#F44336"),
                ("Remove Rear", self.remove_rear, "#F44336")
            ]

        for col, (text, command, bg_color) in enumerate(buttons_config):
            btn = tk.Button(
                self.op_buttons_frame,
                text=text,
                command=command,
                bg=bg_color,
                fg="white",
                font=("Arial", 13, "bold"),  # Scaled up action controls font
                width=15,
                pady=4
            )
            btn.grid(row=0, column=col, padx=6)

    # ==========================================
    # CORE INTERACTION WRAPPERS
    # ==========================================

    def insert_front(self):
        value = self.get_input_value()
        if value is not None:
            self.logic.insert_front(value)
            self.status_label.config(text=f"[DEQUE] Inserted '{value}' at FRONT")
            self.sync_and_animate(spawn_from="LEFT")

    def insert_rear(self):
        value = self.get_input_value()
        if value is not None:
            self.logic.insert_rear(value)
            self.status_label.config(text=f"[DEQUE] Inserted '{value}' at REAR")
            self.sync_and_animate(spawn_from="RIGHT")

    def remove_front(self):
        removed = self.logic.remove_front()
        if removed is not None:
            self.status_label.config(text=f"[DEQUE] Removed FRONT: {removed}")
            self.sync_and_animate(despawn_to="LEFT", removed_value=removed)
        else:
            self.status_label.config(text="Deque is already empty!")

    def remove_rear(self):
        removed = self.logic.remove_rear()
        if removed is not None:
            self.status_label.config(text=f"[DEQUE] Removed REAR: {removed}")
            self.sync_and_animate(despawn_to="RIGHT", removed_value=removed)
        else:
            self.status_label.config(text="Deque is already empty!")

    def stack_push(self):
        value = self.get_input_value()
        if value is not None:
            self.logic.push(value)
            self.status_label.config(text=f"[STACK] Pushed '{value}' to Stack (Rear)")
            self.sync_and_animate(spawn_from="RIGHT")

    def stack_pop(self):
        popped = self.logic.pop()
        if popped is not None:
            self.status_label.config(text=f"[STACK] Popped from Stack: {popped}")
            self.sync_and_animate(despawn_to="RIGHT", removed_value=popped)
        else:
            self.status_label.config(text="Stack Underflow! Empty.")

    def queue_enqueue(self):
        value = self.get_input_value()
        if value is not None:
            self.logic.enqueue(value)
            self.status_label.config(text=f"[QUEUE] Enqueued '{value}' to Rear")
            self.sync_and_animate(spawn_from="RIGHT")

    def queue_dequeue(self):
        dequeued = self.logic.dequeue()
        if dequeued is not None:
            self.status_label.config(text=f"[QUEUE] Dequeued from Front: {dequeued}")
            self.sync_and_animate(despawn_to="LEFT", removed_value=dequeued)
        else:
            self.status_label.config(text="Queue Underflow! Empty.")

    def update_visual(self):
        self.sync_and_animate()

    # ==========================================
    # SLIDING KINETIC ANIMATION ENGINE
    # ==========================================

    def sync_and_animate(self, spawn_from=None, despawn_to=None, removed_value=None):
        backend_items = [str(x) for x in self.logic.get_items()]

        # --- CRITICAL REVISION: SCALED UP GEOMETRY MATRIX ---
        box_width = 120  # Increased from 85
        box_height = 120  # Increased from 85
        spacing = 25  # Increased from 20
        start_x = 50  # Centering offset
        y_center = 120  # Adjusted coordinate height alignment

        # Handle removals (Despawn Transitions)
        if despawn_to is not None:
            if despawn_to == "LEFT" and self.item_registry:
                dropped = self.item_registry.pop(0)
                self.target_positions[dropped[0]] = (-200, y_center)  # Moved further out for larger box
            elif despawn_to == "RIGHT" and self.item_registry:
                dropped = self.item_registry.pop()
                self.target_positions[dropped[0]] = (1350, y_center)

        # Handle additions (Spawn Transitions Initialization)
        if spawn_from is not None:
            self.id_counter += 1
            new_id = f"block_{self.id_counter}"

            if spawn_from == "LEFT":
                self.current_positions[new_id] = (-200, y_center)
                self.item_registry.insert(0, (new_id, backend_items[0]))
            elif spawn_from == "RIGHT":
                self.current_positions[new_id] = (1350, y_center)
                self.item_registry.append((new_id, backend_items[-1]))

        # Safeguard fallback alignment sync check
        if len(self.item_registry) != len(backend_items):
            self.item_registry = []
            self.current_positions.clear()
            for val in backend_items:
                self.id_counter += 1
                new_id = f"block_{self.id_counter}"
                self.item_registry.append((new_id, val))

        # Calculate steady-state destinations for active blocks
        for index, (uid, val) in enumerate(self.item_registry):
            target_x = start_x + index * (box_width + spacing)
            self.target_positions[uid] = (target_x, y_center)
            if uid not in self.current_positions:
                self.current_positions[uid] = (target_x, y_center)

        if not self.animating:
            self.animate_frame_step()

    def animate_frame_step(self):
        self.canvas.delete("all")

        box_width = 120
        box_height = 120
        is_still_moving = False

        # Base container color parameters
        base_box_color = "#4CAF50"
        if self.mode.get() == "STACK":
            base_box_color = "#E91E63"
        elif self.mode.get() == "QUEUE":
            base_box_color = "#FF9800"

        all_tracked_uids = set(self.current_positions.keys())

        for uid in list(all_tracked_uids):
            curr_x, curr_y = self.current_positions[uid]
            dest_x, dest_y = self.target_positions.get(uid, (curr_x, curr_y))

            dx = dest_x - curr_x
            dy = dest_y - curr_y

            if abs(dx) > 0.5 or abs(dy) > 0.5:
                curr_x += dx * self.slide_step_ratio
                curr_y += dy * self.slide_step_ratio
                self.current_positions[uid] = (curr_x, curr_y)
                is_still_moving = True
            else:
                self.current_positions[uid] = (dest_x, dest_y)
                if dest_x < -250 or dest_x > 1400:
                    del self.current_positions[uid]
                    if uid in self.target_positions:
                        del self.target_positions[uid]
                    continue

            x1, y1 = curr_x, curr_y
            x2, y2 = x1 + box_width, y1 + box_height

            registry_uids = [item[0] for item in self.item_registry]

            # -----------------------------------------------------
            # CRITICAL REVISION: ADVANCED DYNAMIC STATE COLORATION
            # -----------------------------------------------------
            if uid in registry_uids:
                index = registry_uids.index(uid)
                value_text = self.item_registry[index][1]

                # If current position is far from its resting spot, it is arriving!
                # Render with a distinct electric cyan border outline highlighting entry.
                if abs(dx) > 10:
                    box_color = base_box_color
                    border_color = "#00E5FF"
                    border_thickness = 4
                else:
                    box_color = base_box_color
                    border_color = "white"
                    border_thickness = 2

                # Render Main Card Rectangle Box
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=box_color, outline=border_color,
                                             width=border_thickness)
                # Value label (ENLARGED FONT)
                self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=value_text, fill="white",
                                        font=("Arial", 24, "bold"))
                # Structural index tag (ENLARGED FONT)
                self.canvas.create_text((x1 + x2) / 2, y2 + 25, text=f"Index [{index}]", fill="#E0E0E0",
                                        font=("Arial", 13, "bold"))

                # Expanded layout labels
                if index == 0:
                    label_text = "FRONT" if self.mode.get() != "STACK" else "BOTTOM"
                    self.canvas.create_text((x1 + x2) / 2, y1 - 20, text=label_text, fill="#00FFFF",
                                            font=("Arial", 14, "bold"))

                if index == len(self.item_registry) - 1:
                    label_text = "REAR" if self.mode.get() != "STACK" else "TOP"
                    self.canvas.create_text((x1 + x2) / 2, y1 - 45, text=label_text, fill="#FFD700",
                                            font=("Arial", 14, "bold"))
            else:
                # IT'S LEAVING! Turn it solid clear red instantly as requested by professor
                self.canvas.create_rectangle(x1, y1, x2, y2, fill="#D50000", outline="white", width=3)
                # Keep showing value text while sliding out so viewers track it clearly
                self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text="✕", fill="white",
                                        font=("Arial", 26, "bold"))

        if len(self.item_registry) == 0 and not is_still_moving:
            self.canvas.create_text(590, 160, text=f"{self.mode.get()} Container Empty", fill="#777777",
                                    font=("Arial", 24, "bold"))

        if is_still_moving:
            self.animating = True
            self.root.after(self.animation_speed_ms, self.animate_frame_step)
        else:
            self.animating = False