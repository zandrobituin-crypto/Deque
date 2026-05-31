class DequeLogic:

    def __init__(self):

        # EMPTY LIST
        self.deque = []

    # ======================================
    # DEQUE OPERATIONS
    # ======================================

    def insert_front(self, value):

        # INSERT AT INDEX 0
        self.deque.insert(0, value)

    def insert_rear(self, value):

        # ADD AT END
        self.deque.append(value)

    def remove_front(self):

        # CHECK IF EMPTY
        if len(self.deque) == 0:
            return None

        # REMOVE FIRST ELEMENT
        return self.deque.pop(0)

    def remove_rear(self):

        # CHECK IF EMPTY
        if len(self.deque) == 0:
            return None

        # REMOVE LAST ELEMENT
        return self.deque.pop()

    # ======================================
    # STACK OPERATIONS (LIFO)
    # ======================================

    def push(self, value):

        # PUSH = INSERT AT REAR
        self.deque.append(value)

    def pop(self):

        if len(self.deque) == 0:
            return None

        return self.deque.pop()

    # ======================================
    # QUEUE OPERATIONS (FIFO)
    # ======================================

    def enqueue(self, value):

        # ENQUEUE = INSERT AT REAR
        self.deque.append(value)

    def dequeue(self):

        if len(self.deque) == 0:
            return None

        # REMOVE FIRST
        return self.deque.pop(0)

    # ======================================
    # GET ITEMS
    # ======================================

    def get_items(self):

        return self.deque

    # ======================================
    # CLEAR DEQUE
    # ======================================

    def clear(self):

        self.deque = []