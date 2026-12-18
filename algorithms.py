from collections import deque
from heapq import heappush, heappop
from time import perf_counter
import random
import tracemalloc

NAMES = ('BFS', 'DFS', 'UCS', 'A*')

def search(grid, start, end, name):
    rows, cols = len(grid), len(grid[0])
    if name not in NAMES or any(not (0 <= r < rows and 0 <= c < cols and grid[r][c] == 0) for r,c in (start,end)):
        raise ValueError('Invalid algorithm or blocked endpoint')
    t = perf_counter()
    heap = name in ('UCS','A*')
    frontier = [(0,0,start)] if heap else deque([start])
    parent, distance = {start:None}, {start:0}
    visited = []
    peak = 1
    while frontier:
        if heap:
            _, cost, current = heappop(frontier)
            if cost != distance[current]: continue
        else:
            current = frontier.popleft() if name == 'BFS' else frontier.pop()
        visited.append(current)
        if current == end: break
        r,c = current
        for dr,dc in ((0,1),(1,0),(0,-1),(-1,0)):
            a,b = r+dr,c+dc
            node = (a,b)
            if not (0 <= a < rows and 0 <= b < cols and grid[a][b] == 0): continue
            cost = distance[current]+1
            if node in distance and (not heap or cost >= distance[node]): continue
            parent[node],distance[node] = current,cost
            if heap:
                h = abs(a-end[0])+abs(b-end[1]) if name == 'A*' else 0
                heappush(frontier,(cost+h,cost,node))
            else: frontier.append(node)
        peak = max(peak,len(frontier))
    path = []
    if visited[-1] == end:
        node = end
        while node is not None:
            path.append(node); node = parent[node]
        path.reverse()
    return dict(path=path, visited=visited, ms=(perf_counter()-t)*1000, peak=peak)

def measure(g,s,e,k):
    result=search(g,s,e,k)
    tracemalloc.start()
    try:
        search(g,s,e,k)
        result['memory']=tracemalloc.get_traced_memory()[1]/1024
    finally: tracemalloc.stop()
    return result

def maze(n, empty=False, density=.28, cols=None):
    cols = n if cols is None else cols
    g=[[int(not empty and random.random()<density) for _ in range(cols)] for _ in range(n)]
    # Guarantee one route in generated levels; editor can block it.
    r=c=0; g[r][c]=0
    while r<n-1 or c<cols-1:
        if c==cols-1 or (r<n-1 and random.random()<.5): r+=1
        else: c+=1
        g[r][c]=0
    return g

def valid(g,s,e,p):
    return bool(p) and p[0]==s and p[-1]==e and all(0<=r<len(g) and 0<=c<len(g[0]) and g[r][c]==0 for r,c in p) and all(abs(a-c)+abs(b-d)==1 for (a,b),(c,d) in zip(p,p[1:]))

def tests():
    cases=[('Doctor example',[[0,1,0],[0,0,0]],(0,0),(0,2),4),('Multiple paths',[[0]*5 for _ in range(5)],(0,0),(4,4),8),('No path',[[0,1],[1,0]],(0,0),(1,1),None),('Same endpoint',[[0]],(0,0),(0,0),0),('Large grid',[[0]*20 for _ in range(20)],(0,0),(19,19),38)]
    output=[]
    for label,g,s,e,expected in cases:
        row=[]
        for k in NAMES:
            p=search(g,s,e,k)['path']
            ok=not p if expected is None else valid(g,s,e,p) and (len(p)-1==expected or k=='DFS')
            row.append(ok)
        output.append((label,row))
    return output
