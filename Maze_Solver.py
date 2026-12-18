import pygame as pg
from pathlib import Path
from functools import lru_cache
import csv
from algorithms import NAMES, search, measure, maze, tests

W,H=1280,720
GOLD='#f5c38c'; CREAM='#fff0dc'; PINK='#ff5599'; GREEN='#a5ed83'
ROOT=Path(__file__).parent
LEVELS={'Easy':.15,'Medium':.25,'Hard':.35}
SIZES=(5,8,10,12,15,20,25,30,40,50)

def main():
    pg.init()
    screen=pg.display.set_mode((W,H),pg.RESIZABLE)
    pg.display.set_caption('ECU | Maze Solver')
    canvas=pg.Surface((W,H)); clock=pg.time.Clock()
    home=pg.transform.smoothscale(pg.image.load(str(ROOT/'assets/home.png')).convert(),(W,H))
    setup=pg.image.load(str(ROOT/'assets/setup.png')).convert()
    robot=pg.image.load(str(ROOT/'assets/robot.png')).convert_alpha()
    flag=pg.image.load(str(ROOT/'assets/flag.png')).convert_alpha()
    background=pg.Surface((W,H))
    for y in range(H):
        f=y/H; pg.draw.line(background,(int(47-27*f),int(12-5*f),int(25-12*f)),(0,y),(W,y))
    @lru_cache(maxsize=32)
    def font(size,serif=False): return pg.font.SysFont('georgia' if serif else 'segoeui',size,bold=serif or size>=24)
    @lru_cache(maxsize=1500)
    def label(s,size,color,serif): return font(size,serif).render(s,True,color)
    def text(s,x,y,size=20,color=CREAM,center=False,serif=False):
        img=label(str(s),size,color,serif); canvas.blit(img,img.get_rect(center=(x,y)) if center else (x,y))
    @lru_cache(maxsize=128)
    def plate(w,h,active=False):
        surf=pg.Surface((w,h),pg.SRCALPHA)
        for y in range(h):
            f=y/max(1,h-1); base=(126,27,60) if active else (62,17,32)
            pg.draw.line(surf,tuple(max(0,int(v*(1-.45*f))) for v in base),(0,y),(w,y))
        mask=pg.Surface((w,h),pg.SRCALPHA); pg.draw.rect(mask,(255,255,255,255),mask.get_rect(),border_radius=12)
        surf.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        pg.draw.rect(surf,'#8e4355',surf.get_rect(),2,border_radius=12)
        pg.draw.rect(surf,GOLD,surf.get_rect().inflate(-4,-4),1,border_radius=10)
        return surf
    def panel(x,y,w,h,active=False): canvas.blit(plate(w,h,active),(x,y))
    buttons=[]; mouse=(0,0)
    def button(s,x,y,w,h,action=None,active=False):
        rect=pg.Rect(x,y,w,h); panel(x,y,w,h,active or rect.collidepoint(mouse)); text(s,x+w//2,y+h//2,19,center=True); buttons.append((rect,action or s))
    def heading(s):
        panel(325,14,630,58); text(s,640,43,31,GOLD,True,True)
        button('Home',20,22,115,42); button('Setup',145,22,115,42); button('Game',1020,22,110,42); button('Compare',1140,22,120,42)
    dropdown=False; custom_size=False; field='Rows'; rows_input='15'; cols_input='20'; cols=15; custom_maze=False
    page='Home'; difficulty='Medium'; n=15; grid=maze(n,density=LEVELS[difficulty]); start=(0,0); end=(n-1,n-1); algo='BFS'; mode='Wall'; result=None; step=0; playing=False; speed=4; scroll=0; notice=''; comparison=[]; running=True; dirty=True; test_rows=tests(); metric='Time'; last=0
    def clear():
        nonlocal result,step,playing,scroll,comparison,notice
        result=None; step=0; playing=False; scroll=0; comparison=[]; notice=''
    def fresh(size,empty=False,width=None):
        nonlocal n,cols,grid,start,end
        n=size; cols=size if width is None else width; grid=maze(n,empty,density=LEVELS[difficulty],cols=cols); start=(0,0); end=(n-1,cols-1); clear()
    def compare():
        nonlocal comparison
        comparison=[(k,measure(grid,start,end,k)) for k in NAMES]
    def solve(auto):
        nonlocal result,step,playing,scroll
        result=measure(grid,start,end,algo); step=0 if auto else 1; playing=auto; scroll=0
    def action(a):
        nonlocal page,algo,mode,step,playing,speed,scroll,notice,running,metric,difficulty,dropdown,custom_size,field,rows_input,cols_input,custom_maze
        if a in ('Home','Setup','Game','Compare','Performance','Requirements','About'):
            page=a; playing=False; dropdown=False
            if a in ('Compare','Performance'): compare()
        elif a in NAMES: algo=a; clear()
        elif a in LEVELS:
            difficulty=a; fresh(n,custom_maze,cols)
        elif a=='Dropdown': dropdown=not dropdown
        elif a.startswith('Size:'):
            dropdown=False; custom_size=False; fresh(int(a.split(':')[1]),custom_maze)
        elif a=='CustomSize':
            dropdown=False; custom_size=True; rows_input=str(n); cols_input=str(cols)
        elif a in ('Rows','Columns'): field=a
        elif a=='Create':
            if custom_size:
                if not (rows_input.isdigit() and cols_input.isdigit() and 2<=int(rows_input)<=50 and 2<=int(cols_input)<=50):
                    notice='Enter rows and columns from 2 to 50.'; return
                fresh(int(rows_input),custom_maze,int(cols_input))
            else: fresh(n,custom_maze,cols)
            page='Game'; dropdown=False
        elif a=='Random':
            custom_maze=False; fresh(n,False,cols)
        elif a=='Custom':
            custom_maze=True; fresh(n,True,cols)
        elif a in ('Wall','Start','End'): mode=a
        elif a=='Solve': solve(True)
        elif a=='Step':
            if result is None: solve(False)
            else: step=min(step+1,len(result['visited'])+len(result['path']))
            playing=False
        elif a=='Pause':
            if result and step<len(result['visited'])+len(result['path']): playing=not playing
        elif a=='Reset': clear()
        elif a=='Speed': speed={1:4,4:16,16:64,64:1}[speed]
        elif a=='Prev': scroll=max(0,scroll-1)
        elif a=='Next': scroll+=1
        elif a in ('Time','Nodes','Memory'): metric=a
        elif a=='Export':
            with (ROOT/'results.csv').open('w',newline='') as f:
                w=csv.writer(f); w.writerow(['Algorithm','Status','Moves','Visited','Time_ms','Peak_KiB','Path'])
                for k,d in comparison: w.writerow([k,'Found' if d['path'] else 'No Path',len(d['path'])-1 if d['path'] else '',len(d['visited']),d['ms'],d['memory'],d['path']])
            notice='Saved results.csv'
        elif a=='Exit': running=False
    def logical(p):
        sw,sh=screen.get_size(); scale=min(sw/W,sh/H); return ((p[0]-(sw-W*scale)/2)/scale,(p[1]-(sh-H*scale)/2)/scale)
    @lru_cache(maxsize=64)
    def tile(cell,color):
        s=pg.Surface((cell-2,cell-2)); s.fill(color); pg.draw.rect(s,'#b38b79' if color=='#f4e4ce' else '#783044',s.get_rect(),1,border_radius=3); return s
    @lru_cache(maxsize=8)
    def bot(cell): return pg.transform.smoothscale(robot,(cell,cell))
    @lru_cache(maxsize=8)
    def goal(cell): return pg.transform.smoothscale(flag,(cell,cell))
    @lru_cache(maxsize=8)
    def hover_image(rect_tuple):
        rect=pg.Rect(rect_tuple); img=home.subsurface(rect).copy(); img.fill((18,8,10),special_flags=pg.BLEND_RGB_ADD); return img
    while running:
        cell=480//max(n,cols); gx=350+(480-cell*cols)//2; gy=120+(480-cell*n)//2
        oldhover=tuple(a for r,a in buttons if r.collidepoint(mouse)); mouse=logical(pg.mouse.get_pos())
        if oldhover!=tuple(a for r,a in buttons if r.collidepoint(mouse)): dirty=True
        for ev in pg.event.get():
            if ev.type==pg.QUIT: running=False
            elif ev.type==pg.VIDEORESIZE: screen=pg.display.set_mode(ev.size,pg.RESIZABLE); dirty=True
            elif ev.type==pg.KEYDOWN and ev.key==pg.K_ESCAPE: page='Home'; playing=False; dirty=True
            elif ev.type==pg.KEYDOWN and page=='Setup' and custom_size:
                value=rows_input if field=='Rows' else cols_input
                if ev.key==pg.K_BACKSPACE: value=value[:-1]
                elif ev.unicode.isdigit() and len(value)<2: value+=ev.unicode
                if field=='Rows': rows_input=value
                else: cols_input=value
                dirty=True
            elif ev.type==pg.MOUSEBUTTONDOWN and ev.button==1:
                pos=logical(ev.pos); dirty=True
                for rect,a in reversed(buttons):
                    if rect.collidepoint(pos): action(a); break
                else:
                    if page=='Game':
                        r,c=int((pos[1]-gy)//cell),int((pos[0]-gx)//cell)
                        if 0<=r<n and 0<=c<cols:
                            node=(r,c)
                            if mode=='Wall' and node not in (start,end): grid[r][c]^=1; clear()
                            elif mode in ('Start','End') and not grid[r][c]:
                                if mode=='Start': start=node
                                else: end=node
                                clear()
                            else: notice='Endpoints must remain open.'
        now=pg.time.get_ticks()
        if playing and result and now-last>=30:
            last=now; step=min(step+speed,len(result['visited'])+len(result['path'])); playing=step<len(result['visited'])+len(result['path']); dirty=True
        if not dirty: clock.tick(60); continue
        dirty=False; buttons.clear(); canvas.blit(background,(0,0))
        if page=='Home':
            canvas.blit(home,(0,0))
            for y,h,a in [(168,46,'Setup'),(220,41,'Compare'),(267,39,'Performance'),(311,39,'Requirements'),(357,42,'About')]:
                rect=pg.Rect(round(289*W/831),round(y*H/418),round(298*W/831),round(h*H/418)); buttons.append((rect,a))
                if rect.collidepoint(mouse):
                    # Soft highlight clipped to the actual rounded button, no outline.
                    glow=pg.Surface(rect.size,pg.SRCALPHA); pg.draw.rect(glow,(255,180,200,25),glow.get_rect().inflate(-6,-4),border_radius=rect.height//2); canvas.blit(glow,rect)
            for x,a in [(698,'Home'),(750,'Setup'),(802,'About')]:
                buttons.append((pg.Rect(int((x-20)*W/831),int(9*H/418),int(40*W/831),int(42*H/418)),a))
            button('Exit',1150,665,105,40)
        elif page=='Setup':
            canvas.blit(setup,(0,0))
            # Preserve the original artwork; replace only the dynamic central controls.
            pg.draw.rect(canvas,'#38101e',(225,168,835,410),border_radius=20)
            text('Difficulty Level',255,184,23,GOLD)
            for i,k in enumerate(LEVELS): button(k+' '+('*'*(i+1)),470+i*195,178,180,45,k,k==difficulty)
            text('Grid Size',255,249,23,GOLD)
            button(('Custom Size' if custom_size else f'{n} x {cols}')+'    v',470,239,570,48,'Dropdown',True)
            if custom_size:
                button('Rows: '+rows_input,470,296,270,43,'Rows',field=='Rows')
                button('Columns: '+cols_input,755,296,285,43,'Columns',field=='Columns')
                text('Click a field and type (2 - 50).',470,343,16,GOLD)
            text('Maze Type',255,370,23,GOLD)
            button('Random Maze',470,360,270,48,'Random',not custom_maze)
            button('Custom Maze',755,360,285,48,'Custom',custom_maze)
            text('Select Algorithm',255,438,23,GOLD)
            for i,k in enumerate(NAMES): button(k,470+i*145,428,135,46,k,k==algo)
            text(f'Selected Size: {rows_input if custom_size else n} x {cols_input if custom_size else cols}',255,510,21)
            total=int(rows_input or '0')*int(cols_input or '0') if custom_size else n*cols
            text(f'Total Cells (n): {total}',750,510,21)
            text(notice or 'Four directions only | No diagonal moves',255,545,17,GOLD)
            buttons.extend([(pg.Rect(15,8,65,60),'Home'),(pg.Rect(1200,8,65,60),'Home'),(pg.Rect(445,608,390,82),'Create')])
            if dropdown:
                panel(470,288,570,265)
                for i,v in enumerate(SIZES): button(f'{v} x {v}',480+(i%2)*275,297+(i//2)*41,265,37,f'Size:{v}',n==v and cols==v)
                button('Custom Size',480,507,540,37,'CustomSize')
        elif page=='Game':
            heading('Maze Solver'); panel(20,95,300,520); panel(335,95,510,520); panel(860,95,400,520)
            text('Algorithm',40,110,25,GOLD,serif=True)
            for i,k in enumerate(NAMES): button(k,40+i%2*135,150+i//2*45,125,39,k,k==algo)
            text('Legend',40,250,25,GOLD,serif=True)
            for i,(s,c) in enumerate([('Start / Robot','#56b7d6'),('End / Goal',GREEN),('Open cell (0)','#f4e4ce'),('Wall (1)','#491224'),('Visited node','#bc587c'),('Solution path',PINK)]):
                
                if i<2: canvas.blit(bot(30) if i==0 else goal(30),(38,285+i*34))
                else: pg.draw.rect(canvas,c,(42,290+i*34,22,22),border_radius=4)
                text(s,78,289+i*34,19)
            text('Maze editor',40,505,20,GOLD)
            for i,k in enumerate(('Wall','Start','End')): button(k,40+i*90,540,82,42,k,k==mode)
            d=result or dict(path=[],visited=[],ms=0,memory=0,peak=0); p,v=d['path'],d['visited']; shown=set(v[:step]); done=result is not None and step>=len(v)+len(p); route=p[:max(0,step-len(v))]
            for r in range(n):
                for c in range(cols):
                    node=(r,c); color='#491224' if grid[r][c] else '#f4e4ce'
                    if node in shown: color='#bc587c'
                    if node==start: color='#56b7d6'
                    if node==end: color=GREEN
                    canvas.blit(tile(cell,color),(gx+c*cell,gy+r*cell))
            pts=[(gx+c*cell+cell//2,gy+r*cell+cell//2) for r,c in route]
            if len(pts)>1:
                pg.draw.lines(canvas,'#a92a60',False,pts,max(5,cell//3)); pg.draw.lines(canvas,PINK,False,pts,max(1,min(4,cell//3)))
            for pt in pts: pg.draw.circle(canvas,'#fff0dc',pt,max(1,min(3,cell//4)))
            ex,ey=gx+end[1]*cell,gy+end[0]*cell
            canvas.blit(goal(cell),(ex,ey))
            r,c=route[-1] if route else start; canvas.blit(bot(cell),(gx+c*cell,gy+r*cell))
            text('Live Statistics',880,112,26,GOLD,serif=True)
            for i,s in enumerate([f'{difficulty} | {n} x {cols} | {algo}',f'Nodes explored: {len(shown)}',f'Path length: {len(p)-1 if done and p else "--"}',f'Execution: {d["ms"]:.4f} ms',f'Peak traced memory: {d["memory"]:.2f} KiB',f'Start {start}   End {end}']): text(s,880,155+i*31,19)
            status='Path Found' if done and p else 'No Path Found' if done else 'Searching...' if result else 'Ready'
            panel(880,350,360,50,True); text(status,1060,375,25,GREEN if done and p else CREAM,True)
            text('Path coordinates (row, col)',880,414,20,GOLD)
            lines=[str(p[i:i+3]) for i in range(0,len(p),3)] if done else []; scroll=min(scroll,max(0,len(lines)-3))
            for i,s in enumerate(lines[scroll:scroll+3]): text(s,880,447+i*23,17)
            button('Prev',880,535,90,38); button('Next',980,535,90,38); button(f'Speed x{speed}',1080,535,160,38,'Speed')
            text(notice,880,582,16,GOLD)
            for i,(s,a) in enumerate([('Step by Step','Step'),('Solve Automatically','Solve'),('Pause / Resume','Pause'),('Reset','Reset'),('New Maze','Random'),('Compare All','Compare')]): button(s,20+i*210,645,200,50,a,a=='Solve')
        elif page in ('Compare','Performance'):
            heading('Algorithm Comparison' if page=='Compare' else 'Performance Analysis')
            panel(20,95,735,265); panel(770,95,490,265); panel(20,375,735,265); panel(770,375,490,265)
            text('Results Comparison',40,110,25,GOLD,serif=True); text('Theoretical Analysis',790,110,25,GOLD,serif=True)
            xs=[40,160,260,350,455,580,680]
            for x,s in zip(xs,['Algorithm','Result','Moves','Nodes','Time ms','KiB','Peak']): text(s,x,155,16,GOLD)
            for i,(k,d) in enumerate(comparison):
                y=185+i*39; p=d['path']; pg.draw.rect(canvas,'#501b30',(33,y-3,710,34),border_radius=5)
                for x,s in zip(xs,[k,'Found' if p else 'No Path',len(p)-1 if p else '--',len(d['visited']),f'{d["ms"]:.4f}',f'{d["memory"]:.1f}',d['peak']]): text(s,x,y,17)
            for x,t in [(790,'Algorithm'),(920,'Time Complexity'),(1090,'Space Complexity')]: text(t,x,153,15,GOLD)
            for i,k in enumerate(NAMES):
                y=181+i*27; text(k,790,y,17); text('O(n log n)' if i>=2 else 'O(n)',920,y,17); text('O(n)',1090,y,17)
            text('n = R x C (total cells)',790,295,16,GOLD)
            text('R = Rows  |  C = Columns  |  Worst case',790,320,15,GOLD)
            text('Testing Results',40,390,25,GOLD,serif=True)
            for i,k in enumerate(NAMES): text(k,340+i*99,435,17,GOLD)
            for i,(s,row) in enumerate(test_rows):
                text(s,40,468+i*29,18)
                for j,ok in enumerate(row): text('PASS' if ok else 'FAIL',340+j*99,468+i*29,17,GREEN if ok else PINK)
            text('Performance Comparison',790,390,25,GOLD,serif=True)
            vals=[d[{'Time':'ms','Nodes':'visited','Memory':'memory'}[metric]] for _,d in comparison]; vals=[len(v) if isinstance(v,list) else v for v in vals]; maximum=max([.000001]+vals)
            for i,((k,_),v) in enumerate(zip(comparison,vals)):
                y=440+i*37; text(k,790,y,17); pg.draw.rect(canvas,[PINK,GOLD,'#c6d483','#b477ca'][i],(880,y,int(240*v/maximum),22),border_radius=4); text(f'{v:.3f}' if metric=='Time' else f'{v:.1f}',1130,y,16)
            for i,k in enumerate(('Time','Nodes','Memory')): button(k,790+i*145,590,135,35,k,k==metric)
            button('Export CSV',25,660,180,42,'Export'); text(notice,225,670,18,GOLD); text('Same maze for all algorithms',800,670,19)
        else:
            heading('Project Requirements' if page=='Requirements' else 'About & Team')
            lines=['At least two algorithms: BFS, DFS, UCS, A*','Functional GUI with editable maze and endpoints','Calculate Time Complexity and Space Complexity','Test and compare all approaches on identical inputs','Valid route coordinates or No Path; four directions only','Start and end must be open; walls cannot be crossed','Team: all members participate in the discussion','Team: no member registered in another team'] if page=='Requirements' else ['Egyptian Chinese University','Faculty of Computers and Information Systems','Theory of Algorithms','Maze Solver | Algorithm Design & Analysis','Team names: add before submission.']
            for i,s in enumerate(lines):
                x=40+(i%2)*610; y=110+(i//2)*115; panel(x,y,590,90); text(s,x+20,y+30,17)
            panel(40,590,1200,85); text('Project Goal: Determine whether the robot can escape and display a valid route.',640,632,23,GOLD,True)
        sw,sh=screen.get_size(); scale=min(sw/W,sh/H); size=(max(1,int(W*scale)),max(1,int(H*scale))); screen.fill('#160911'); screen.blit(canvas if size==(W,H) else pg.transform.scale(canvas,size),((sw-size[0])//2,(sh-size[1])//2)); pg.display.flip(); clock.tick(60)
    pg.quit()

if __name__=='__main__': main()
