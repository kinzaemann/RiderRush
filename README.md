# Rider Rush

Human vs AI Delivery Management Game

## Technologies

- Python
- Pygame
- Matplotlib

## AI Algorithms

- Breadth-First Search (BFS)
- Depth-First Search (DFS)
- A* Search
- Constraint Satisfaction Problem (CSP)
- Hill Climbing

## Team Responsibilities

### Member 1 — Game Integration

- Main game controller
- Human and AI modes
- Difficulty levels
- Scoring system
- Performance analysis
- Final integration

### Member 2 — Graphical User Interface

- Home screen
- Mode and difficulty selection screens
- Gameplay dashboard
- Results screen
- Buttons and graphical elements

### Member 3 — City and Navigation

- City map and road network
- BFS, DFS and A* Search
- Traffic management
- Rider movement
- Route comparison

### Member 4 — Delivery Management and AI

- Order and rider information
- Order generation and management
- CSP order assignment
- Hill Climbing optimization
- Delivery planning

## Common Game Rules

- Each rider can have a maximum of two outstanding assigned orders.
- Every order has a unique ID.
- Food must be collected before delivery.
- Collected orders cannot be transferred to another rider.
- Late deliveries are allowed.
- Orders that cannot be assigned remain pending.
- Human and AI modes use identical scenarios for fair comparison.
- A* is the default navigation algorithm.
- BFS and DFS are available as alternative navigation methods for comparison.
- The AI cannot access future orders or traffic events.

## Development Rules

- Work on your assigned Git branch.
- Do not modify another member's files without discussing the changes.
- Use the common configuration settings.
- Agree on shared function formats before integration.
- Test individual components before merging them.
- Use actual calculated results in performance comparisons.

## Installation

Run:

`python -m pip install -r requirements.txt`

## Running the Game

Run:

`python main.py`