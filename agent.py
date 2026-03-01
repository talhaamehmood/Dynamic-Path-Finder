class Agent:
    def __init__(self, start):
        self.position = start
        self.path = []
        self.path_index = 0

    def set_path(self, path):
        self.path = path
        self.path_index = 0
        # Advance to current position in path if needed
        if path and path[0] == self.position:
            self.path_index = 0

    def step(self):
        """Move one step along path. Returns True if moved."""
        if self.path_index + 1 < len(self.path):
            self.path_index += 1
            self.position = self.path[self.path_index]
            return True
        return False

    def at_goal(self, goal):
        return self.position == goal

    def remaining_path(self):
        return self.path[self.path_index:]