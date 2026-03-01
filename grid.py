import random

class Grid:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.walls = set()
        self.start = (0, 0)
        self.goal = (rows - 1, cols - 1)

    def in_bounds(self, node):
        r, c = node
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_walkable(self, node):
        return node not in self.walls

    def neighbors(self, node):
        r, c = node
        dirs = [(-1,0),(1,0),(0,-1),(0,1)]
        result = []
        for dr, dc in dirs:
            nb = (r+dr, c+dc)
            if self.in_bounds(nb) and self.is_walkable(nb):
                result.append(nb)
        return result

    def generate_random_map(self, density=0.3):
        self.walls = set()
        for r in range(self.rows):
            for c in range(self.cols):
                node = (r, c)
                if node == self.start or node == self.goal:
                    continue
                if random.random() < density:
                    self.walls.add(node)

    def toggle_wall(self, node):
        if node == self.start or node == self.goal:
            return
        if node in self.walls:
            self.walls.remove(node)
        else:
            self.walls.add(node)

    def spawn_random_obstacle(self, path_set, probability=0.05):
        """Spawn a random wall with given probability. Returns new wall node or None."""
        if random.random() < probability:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.cols - 1)
            node = (r, c)
            if node != self.start and node != self.goal and node not in self.walls:
                self.walls.add(node)
                return node
        return None