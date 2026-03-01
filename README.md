# Dynamic Pathfinding Agent

A grid-based pathfinding visualizer with A\* and Greedy Best-First Search, dynamic obstacles, and real-time re-planning.

## Features

- A\* Search and Greedy Best-First Search
- Manhattan and Euclidean heuristics
- Dynamic obstacles with automatic re-planning
- Interactive map editor (toggle walls, move start/goal)
- Random map generation with configurable obstacle density
- Animated visualization (Visited nodes, Frontier, Final Path, Agent)
- Real-time metrics: Nodes Visited, Path Cost, Execution Time

## Requirements

- Python 3.8+
- **No external libraries needed** — uses only the standard library (`tkinter` is built-in)

## How to Run

```bash
python main.py
```

> On some Linux systems, install tkinter with: `sudo apt-get install python3-tk`

## Usage Guide

1. **Set grid size** using the Rows/Cols spinboxes, then click **New Grid**
2. **Generate a map** with **Random Map** or click cells to toggle walls manually
3. **Choose algorithm**: A\* or Greedy BFS
4. **Choose heuristic**: Manhattan or Euclidean
5. **Enable Dynamic Mode** to have obstacles spawn while the agent moves
6. Click **▶ Run** to start the search and animation
7. Use **Edit Mode** radio buttons to move the Start/Goal or toggle walls

## File Structure

```
dynamic-pathfinding-agent/
├── main.py          # GUI + main application logic
├── grid.py          # Grid class (walls, neighbors, obstacle spawning)
├── algorithms.py    # A* and GBFS implementations
├── heuristics.py    # Manhattan and Euclidean distance functions
├── agent.py         # Agent class (position, path following)
├── utils.py         # Helper utilities
├── README.md
└── requirements.txt
```

## Color Legend

| Color     | Meaning       |
| --------- | ------------- |
| 🟢 Green  | Start / Path  |
| 🔴 Red    | Goal          |
| 🔵 Blue   | Visited nodes |
| 🟡 Yellow | Frontier      |
| 🟣 Purple | Agent         |
| ⬛ Dark   | Wall          |
