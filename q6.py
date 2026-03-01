import tkinter as tk
from tkinter import ttk, messagebox
import time

from grid import Grid
from algorithms import gbfs, astar
from heuristics import manhattan, euclidean
from agent import Agent
from utils import path_to_set

# ── Colors ──────────────────────────────────────────────────────────────────
C_BG       = "#1e1e2e"
C_EMPTY    = "#313244"
C_WALL     = "#45475a"
C_START    = "#a6e3a1"
C_GOAL     = "#f38ba8"
C_VISITED  = "#89b4fa"
C_FRONTIER = "#f9e2af"
C_PATH     = "#a6e3a1"
C_AGENT    = "#cba6f7"
C_GRID_LINE= "#181825"

CELL = 28          # default cell size in pixels
ANIM_DELAY = 40    # ms between animation frames


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Dynamic Pathfinding Agent")
        self.configure(bg=C_BG)
        self.resizable(True, True)

        # State
        self.grid_obj = None
        self.agent = None
        self.path = []
        self.visited = []
        self.anim_index = 0
        self.anim_id = None
        self.dynamic_id = None
        self.running = False
        self.phase = "idle"   # idle | animating_visited | animating_path | dynamic
        self.edit_mode = None  # None | "wall" | "start" | "goal"

        self._build_ui()
        self._new_grid()

    # ── UI Construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        # Left control panel
        ctrl = tk.Frame(self, bg=C_BG, padx=10, pady=10)
        ctrl.pack(side=tk.LEFT, fill=tk.Y)

        self._section(ctrl, "Grid Settings")
        tk.Label(ctrl, text="Rows:", bg=C_BG, fg="white").pack(anchor="w")
        self.rows_var = tk.IntVar(value=20)
        tk.Spinbox(ctrl, from_=5, to=50, textvariable=self.rows_var, width=6).pack(anchor="w")
        tk.Label(ctrl, text="Cols:", bg=C_BG, fg="white").pack(anchor="w")
        self.cols_var = tk.IntVar(value=20)
        tk.Spinbox(ctrl, from_=5, to=50, textvariable=self.cols_var, width=6).pack(anchor="w")
        tk.Button(ctrl, text="New Grid", command=self._new_grid, bg="#313244", fg="white").pack(fill=tk.X, pady=3)

        self._section(ctrl, "Map")
        tk.Label(ctrl, text="Obstacle %:", bg=C_BG, fg="white").pack(anchor="w")
        self.density_var = tk.DoubleVar(value=30)
        tk.Scale(ctrl, from_=0, to=60, orient=tk.HORIZONTAL, variable=self.density_var,
                 bg=C_BG, fg="white", troughcolor="#313244").pack(fill=tk.X)
        tk.Button(ctrl, text="Random Map", command=self._random_map, bg="#313244", fg="white").pack(fill=tk.X, pady=2)
        tk.Button(ctrl, text="Clear Map", command=self._clear_map, bg="#313244", fg="white").pack(fill=tk.X, pady=2)

        self._section(ctrl, "Edit Mode")
        self.edit_var = tk.StringVar(value="wall")
        for val, lbl in [("wall","Toggle Wall"),("start","Move Start"),("goal","Move Goal")]:
            tk.Radiobutton(ctrl, text=lbl, variable=self.edit_var, value=val,
                           bg=C_BG, fg="white", selectcolor="#313244",
                           activebackground=C_BG).pack(anchor="w")

        self._section(ctrl, "Algorithm")
        self.algo_var = tk.StringVar(value="astar")
        tk.Radiobutton(ctrl, text="A* Search", variable=self.algo_var, value="astar",
                       bg=C_BG, fg="white", selectcolor="#313244", activebackground=C_BG).pack(anchor="w")
        tk.Radiobutton(ctrl, text="Greedy BFS", variable=self.algo_var, value="gbfs",
                       bg=C_BG, fg="white", selectcolor="#313244", activebackground=C_BG).pack(anchor="w")

        self._section(ctrl, "Heuristic")
        self.heur_var = tk.StringVar(value="manhattan")
        tk.Radiobutton(ctrl, text="Manhattan", variable=self.heur_var, value="manhattan",
                       bg=C_BG, fg="white", selectcolor="#313244", activebackground=C_BG).pack(anchor="w")
        tk.Radiobutton(ctrl, text="Euclidean", variable=self.heur_var, value="euclidean",
                       bg=C_BG, fg="white", selectcolor="#313244", activebackground=C_BG).pack(anchor="w")

        self._section(ctrl, "Dynamic Mode")
        self.dynamic_var = tk.BooleanVar(value=False)
        tk.Checkbutton(ctrl, text="Enable Dynamic Obstacles", variable=self.dynamic_var,
                       bg=C_BG, fg="white", selectcolor="#313244", activebackground=C_BG).pack(anchor="w")

        self._section(ctrl, "Controls")
        tk.Button(ctrl, text="▶  Run", command=self._run, bg="#89b4fa", fg="#1e1e2e",
                  font=("Arial",10,"bold")).pack(fill=tk.X, pady=4)
        tk.Button(ctrl, text="⏹  Stop", command=self._stop, bg="#f38ba8", fg="#1e1e2e").pack(fill=tk.X, pady=2)
        tk.Button(ctrl, text="🔄  Reset View", command=self._reset_view, bg="#313244", fg="white").pack(fill=tk.X, pady=2)

        # Metrics
        self._section(ctrl, "Metrics")
        self.lbl_nodes = self._metric_label(ctrl, "Nodes Visited: 0")
        self.lbl_cost  = self._metric_label(ctrl, "Path Cost: 0")
        self.lbl_time  = self._metric_label(ctrl, "Time: 0 ms")
        self.lbl_status= self._metric_label(ctrl, "Status: Idle")

        # Legend
        self._section(ctrl, "Legend")
        for color, label in [(C_START,"Start"),(C_GOAL,"Goal"),(C_AGENT,"Agent"),
                              (C_VISITED,"Visited"),(C_FRONTIER,"Frontier"),
                              (C_PATH,"Path"),(C_WALL,"Wall")]:
            row = tk.Frame(ctrl, bg=C_BG)
            row.pack(anchor="w", pady=1)
            tk.Label(row, bg=color, width=2).pack(side=tk.LEFT, padx=(0,5))
            tk.Label(row, text=label, bg=C_BG, fg="white", font=("Arial",8)).pack(side=tk.LEFT)

        # Canvas area (scrollable)
        canvas_frame = tk.Frame(self, bg=C_BG)
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(canvas_frame, bg=C_BG, highlightthickness=0)
        scrolly = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        scrollx = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=scrolly.set, xscrollcommand=scrollx.set)
        scrollx.pack(side=tk.BOTTOM, fill=tk.X)
        scrolly.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._canvas_click)

    def _section(self, parent, title):
        tk.Label(parent, text=title, bg=C_BG, fg="#cdd6f4",
                 font=("Arial", 9, "bold")).pack(anchor="w", pady=(8,2))

    def _metric_label(self, parent, text):
        lbl = tk.Label(parent, text=text, bg=C_BG, fg="#cdd6f4", font=("Arial", 8))
        lbl.pack(anchor="w")
        return lbl

    # ── Grid Init ────────────────────────────────────────────────────────────

    def _new_grid(self):
        self._stop()
        rows = self.rows_var.get()
        cols = self.cols_var.get()
        self.grid_obj = Grid(rows, cols)
        self.agent = Agent(self.grid_obj.start)
        self.path = []
        self.visited = []
        self._draw_grid()

    def _random_map(self):
        if not self.grid_obj:
            return
        self._stop()
        self.grid_obj.generate_random_map(self.density_var.get() / 100)
        self.agent = Agent(self.grid_obj.start)
        self.path = []
        self.visited = []
        self._draw_grid()

    def _clear_map(self):
        if not self.grid_obj:
            return
        self._stop()
        self.grid_obj.walls = set()
        self.path = []
        self.visited = []
        self._draw_grid()

    def _reset_view(self):
        self._stop()
        if self.grid_obj:
            self.agent = Agent(self.grid_obj.start)
            self.path = []
            self.visited = []
            self._draw_grid()

    # ── Drawing ──────────────────────────────────────────────────────────────

    def _cell_size(self):
        if not self.grid_obj:
            return CELL
        # Auto-fit cell size
        return CELL

    def _draw_grid(self, visited_so_far=None, path_so_far=None, frontier=None):
        if not self.grid_obj:
            return
        g = self.grid_obj
        cs = CELL
        self.canvas.delete("all")

        visited_set = set(visited_so_far) if visited_so_far else set()
        path_set    = set(path_so_far)    if path_so_far    else set()
        frontier_set= set(frontier)       if frontier       else set()

        for r in range(g.rows):
            for c in range(g.cols):
                node = (r, c)
                x1, y1 = c * cs, r * cs
                x2, y2 = x1 + cs, y1 + cs

                if node == g.start:
                    color = C_START
                elif node == g.goal:
                    color = C_GOAL
                elif node == self.agent.position and self.agent.position not in [g.start, g.goal]:
                    color = C_AGENT
                elif node in g.walls:
                    color = C_WALL
                elif node in path_set:
                    color = C_PATH
                elif node in visited_set:
                    color = C_VISITED
                elif node in frontier_set:
                    color = C_FRONTIER
                else:
                    color = C_EMPTY

                self.canvas.create_rectangle(x1, y1, x2, y2,
                                             fill=color, outline=C_GRID_LINE, width=1)

        # Draw agent
        ar, ac = self.agent.position
        ax1, ay1 = ac * cs + 4, ar * cs + 4
        ax2, ay2 = ax1 + cs - 8, ay1 + cs - 8
        self.canvas.create_oval(ax1, ay1, ax2, ay2, fill=C_AGENT, outline="white", width=2)

        total_w = g.cols * cs
        total_h = g.rows * cs
        self.canvas.config(scrollregion=(0, 0, total_w, total_h))

    # ── Canvas click ─────────────────────────────────────────────────────────

    def _canvas_click(self, event):
        if not self.grid_obj or self.running:
            return
        cs = CELL
        c = self.canvas.canvasx(event.x) // cs
        r = self.canvas.canvasy(event.y) // cs
        node = (int(r), int(c))
        if not self.grid_obj.in_bounds(node):
            return
        mode = self.edit_var.get()
        if mode == "wall":
            self.grid_obj.toggle_wall(node)
        elif mode == "start":
            self.grid_obj.start = node
            self.agent.position = node
        elif mode == "goal":
            self.grid_obj.goal = node
        self._draw_grid()

    # ── Run Algorithm ────────────────────────────────────────────────────────

    def _get_heuristic(self):
        return manhattan if self.heur_var.get() == "manhattan" else euclidean

    def _run(self):
        if not self.grid_obj:
            return
        self._stop()
        h = self._get_heuristic()
        algo = self.algo_var.get()
        g = self.grid_obj

        if algo == "astar":
            path, visited, elapsed = astar(g, g.start, g.goal, h)
        else:
            path, visited, elapsed = gbfs(g, g.start, g.goal, h)

        self.visited = visited
        self.path = path if path else []
        self.elapsed = elapsed

        # Update metrics
        self.lbl_nodes.config(text=f"Nodes Visited: {len(visited)}")
        self.lbl_cost.config(text=f"Path Cost: {len(self.path)-1 if self.path else 'N/A'}")
        self.lbl_time.config(text=f"Time: {elapsed:.2f} ms")
        self.lbl_status.config(text="Status: Found!" if path else "Status: No Path!")

        if not path:
            messagebox.showwarning("No Path", "No path found! Try removing some walls.")
            self._draw_grid(visited_so_far=visited)
            return

        # Animate visited nodes first
        self.running = True
        self.anim_index = 0
        self.phase = "animating_visited"
        self._animate_visited()

    def _animate_visited(self):
        if not self.running:
            return
        if self.anim_index <= len(self.visited):
            self._draw_grid(visited_so_far=self.visited[:self.anim_index])
            self.anim_index += 1
            self.anim_id = self.after(15, self._animate_visited)
        else:
            self.phase = "animating_path"
            self.anim_index = 0
            self._animate_path()

    def _animate_path(self):
        if not self.running:
            return
        if self.anim_index <= len(self.path):
            self._draw_grid(visited_so_far=self.visited,
                            path_so_far=self.path[:self.anim_index])
            self.anim_index += 1
            self.anim_id = self.after(30, self._animate_path)
        else:
            self.phase = "dynamic" if self.dynamic_var.get() else "idle"
            if self.dynamic_var.get():
                self.agent = Agent(self.grid_obj.start)
                self.agent.set_path(self.path)
                self._run_dynamic()
            else:
                self.running = False

    def _run_dynamic(self):
        if not self.running or not self.dynamic_var.get():
            return

        g = self.grid_obj
        # Spawn a random obstacle
        new_wall = g.spawn_random_obstacle(path_to_set(self.agent.remaining_path()), probability=0.08)

        if new_wall and new_wall in path_to_set(self.agent.remaining_path()):
            # Replan from current position
            self.lbl_status.config(text="Status: Replanning...")
            h = self._get_heuristic()
            algo = self.algo_var.get()
            if algo == "astar":
                new_path, new_visited, elapsed = astar(g, self.agent.position, g.goal, h)
            else:
                new_path, new_visited, elapsed = gbfs(g, self.agent.position, g.goal, h)

            if new_path:
                self.path = new_path
                self.visited = new_visited
                self.agent.set_path(new_path)
                self.lbl_nodes.config(text=f"Nodes Visited: {len(new_visited)}")
                self.lbl_cost.config(text=f"Path Cost: {len(new_path)-1}")
                self.lbl_time.config(text=f"Time: {elapsed:.2f} ms")
                self.lbl_status.config(text="Status: Replanned!")
            else:
                self.lbl_status.config(text="Status: Blocked!")
                self.running = False
                return

        # Move agent one step
        moved = self.agent.step()
        self._draw_grid(visited_so_far=self.visited, path_so_far=self.path)

        if self.agent.at_goal(g.goal):
            self.lbl_status.config(text="Status: Goal Reached!")
            self.running = False
            return

        if moved:
            self.dynamic_id = self.after(ANIM_DELAY, self._run_dynamic)
        else:
            self.lbl_status.config(text="Status: Stuck!")
            self.running = False

    def _stop(self):
        self.running = False
        if self.anim_id:
            self.after_cancel(self.anim_id)
            self.anim_id = None
        if self.dynamic_id:
            self.after_cancel(self.dynamic_id)
            self.dynamic_id = None
        self.phase = "idle"


if __name__ == "__main__":
    app = App()
    app.mainloop()