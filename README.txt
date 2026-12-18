Maze Solver (Theory of Algorithms, Project 32)
Algorithms: BFS, DFS, UCS, A*

FILES
  algorithms.py      the four search algorithms, maze generator, validator and tests (no GUI code)
  Maze_Solver.py     Pygame GUI
  benchmark.py       performance tests: 3 grid sizes x 5 runs, average times, CSV + charts
  datasets/          the exact mazes used by the benchmark (0 = open, 1 = wall)
  results/           benchmark_results.csv and chart_*.png
  Project_Report.docx  full report (analysis, pseudocode, complexity, results, conclusion)

RUN THE GUI
  1. Install Python 3.12, then:  pip install -r requirements.txt
  2. Double-click Run.bat  (or: python Maze_Solver.py)
  3. Setup: choose difficulty, open size dropdown, choose preset or Custom Size (2-50 rows and columns),
     choose maze type and algorithm, then Create Maze. Custom maze starts empty; edit walls and endpoints in Game.

RUN THE ALGORITHM TESTS (no GUI needed)
  python -c "import algorithms; print(algorithms.tests())"

RUN THE BENCHMARK
  pip install matplotlib
  python benchmark.py
