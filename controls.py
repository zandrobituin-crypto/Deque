import random


class AnimationControls:

    def __init__(self, app):
        self.app = app
        self.running = False

    def start(self):
        self.running = True
        self.run_auto()

    def pause(self):
        self.running = False

    def reset(self):
        self.running = False
        self.app.logic.clear()
        self.app.sync_and_animate()

    def step(self):
        self.execute_random_operation()

    def run_auto(self):
        if self.running:
            if not self.app.animating:
                self.execute_random_operation()
                speed = self.app.speed_slider.get()
                self.app.root.after(speed, self.run_auto)
            else:
                self.app.root.after(50, self.run_auto)

    def execute_random_operation(self):
        current_mode = self.app.mode.get()

        if current_mode == "STACK":
            operations = [self.auto_push, self.auto_pop]
        elif current_mode == "QUEUE":
            operations = [self.auto_enqueue, self.auto_dequeue]
        else:  # DEQUE
            operations = [
                self.auto_insert_front,
                self.auto_insert_rear,
                self.auto_remove_front,
                self.auto_remove_rear
            ]

        operation = random.choice(operations)
        operation()

    # -----------------------------
    # AUTO OPERATIONS DIRECTIONS LINK
    # -----------------------------

    def auto_insert_front(self):
        value = random.randint(1, 99)
        self.app.logic.insert_front(value)
        self.app.status_label.config(text=f"[AUTO DEQUE] Inserted '{value}' at FRONT")
        self.app.sync_and_animate(spawn_from="LEFT")

    def auto_insert_rear(self):
        value = random.randint(1, 99)
        self.app.logic.insert_rear(value)
        self.app.status_label.config(text=f"[AUTO DEQUE] Inserted '{value}' at REAR")
        self.app.sync_and_animate(spawn_from="RIGHT")

    def auto_remove_front(self):
        removed = self.app.logic.remove_front()
        if removed is not None:
            self.app.status_label.config(text=f"[AUTO DEQUE] Removed FRONT: {removed}")
            self.app.sync_and_animate(despawn_to="LEFT", removed_value=removed)

    def auto_remove_rear(self):
        removed = self.app.logic.remove_rear()
        if removed is not None:
            self.app.status_label.config(text=f"[AUTO DEQUE] Removed REAR: {removed}")
            self.app.sync_and_animate(despawn_to="RIGHT", removed_value=removed)

    def auto_push(self):
        value = random.randint(1, 99)
        self.app.logic.push(value)
        self.app.status_label.config(text=f"[AUTO STACK] Pushed '{value}' to Stack (Rear)")
        self.app.sync_and_animate(spawn_from="RIGHT")

    def auto_pop(self):
        popped = self.app.logic.pop()
        if popped is not None:
            self.app.status_label.config(text=f"[AUTO STACK] Popped from Stack: {popped}")
            self.app.sync_and_animate(despawn_to="RIGHT", removed_value=popped)

    def auto_enqueue(self):
        value = random.randint(1, 99)
        self.app.logic.enqueue(value)
        self.app.status_label.config(text=f"[AUTO QUEUE] Enqueued '{value}' to Rear")
        self.app.sync_and_animate(spawn_from="RIGHT")

    def auto_dequeue(self):
        dequeued = self.app.logic.dequeue()
        if dequeued is not None:
            self.app.status_label.config(text=f"[AUTO QUEUE] Dequeued from Front: {dequeued}")
            self.app.sync_and_animate(despawn_to="LEFT", removed_value=dequeued)