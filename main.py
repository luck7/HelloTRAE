"""Battle City inspired arcade game. Run: python game.py"""
import os, random, math
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
os.environ.setdefault('SDL_VIDEO_CENTERED', '1')
import pygame
# PGZero's prepare_mod can replace __file__; capture our own path first.
GAME_DIR = os.path.dirname(os.path.abspath(__file__))
import pgzrun
from stage_maps import STAGE_MAPS

LOGICAL_WIDTH, LOGICAL_HEIGHT = 512, 480
WIDTH, HEIGHT = LOGICAL_WIDTH * 2, LOGICAL_HEIGHT * 2
canvas = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT))
TITLE = 'Battle City'
S = 2
OX, OY = 32, 32
N, TILE = 26, 8
BOARD = N*TILE
FPS = 60
ENEMY_SPAWN_FRAMES = 4
ENEMY_SPAWN_TICKS = ENEMY_SPAWN_FRAMES * 9
DIRS = [(0,-1),(-1,0),(0,1),(1,0)]
BLACK=(0,0,0); WHITE=(235,235,235); GREY=(110,110,110)
atlas = pygame.image.load(os.path.join(GAME_DIR, 'images', 'sprite.png'))
reference_screens = {name: pygame.transform.scale(
    pygame.image.load(os.path.join(GAME_DIR, 'images', 'screen_'+name+'.png')),
    (LOGICAL_WIDTH, LOGICAL_HEIGHT))
    for name in ('title', 'gameover', 'demo')}


def sprite(x,y,w=16,h=16, transparent=True):
    img=atlas.subsurface(pygame.Rect(x,y,w,h)).copy()
    if transparent: img.set_colorkey((0,0,0))
    return pygame.transform.scale(img,(w*S,h*S))

def rect(x,y,w,h): return pygame.Rect(round(OX+x*S),round(OY+y*S),round(w*S),round(h*S))
FONT_PATH = os.path.join(GAME_DIR, 'fonts', 'PressStart2P.ttf')
_font_cache = {}
def get_font(size):
    size = max(8, int(size))
    if size not in _font_cache: _font_cache[size] = pygame.font.Font(FONT_PATH, size)
    return _font_cache[size]
def text(s,x,y,size=20,color=WHITE):
    # Press Start 2P has a wider glyph than PGZero's default font.
    image = get_font(size * 0.62).render(str(s), False, color)
    screen.surface.blit(image, (x,y))
def blit(s,x,y): screen.surface.blit(s,(round(OX+x*S),round(OY+y*S)))

# Atlas is arranged in 16-pixel cells: direction pairs, with two animation frames.
tanks={}
for color,base in [('p1',(0,0)),('p2',(0,128)),('enemy',(128,64)),('red',(128,192))]:
    for typ in range(4):
        for d in range(4):
            for frame in range(2):
                tanks[color,typ,d,frame]=sprite(base[0]+d*32+frame*16,base[1]+typ*16)
brick=sprite(256,0,8,8,False); steel=sprite(256,16,8,8,False)
water=[sprite(256+i*8,32,8,8,False) for i in range(2)]
tree=sprite(272,32,8,8,True); ice=sprite(288,32,8,8,False)
eagle=sprite(304,32,16,16); flag=sprite(320,32,16,16)
bonusicons=[sprite(256+i*16,112,16,16) for i in range(6)]
score_sprites=[sprite(288+i*16,160,16,16) for i in range(5)]
# Bullet sprites in sprite.png are ordered as up, left, down, right (matches DIRS)
bulletsprites=[sprite(320+i*8,100,8,8) for i in range(4)]
bullet_explosions=[sprite(256+i*16,128,16,16) for i in range(3)]
enemy_spawn=[sprite(256+i*16,96,16,16) for i in range(ENEMY_SPAWN_FRAMES)]
shield=[sprite(256+i*16,144,16,16) for i in range(2)]
big_explosions=[sprite(304+i*32,128,32,32) for i in range(2)]

# Maps are 26x26 half-tank tiles, so each brick can be destroyed independently.
def make_map(stage):
    if stage in STAGE_MAPS:
        return [list(row) for row in STAGE_MAPS[stage]]
    m=[[' ']*N for _ in range(N)]
    def block(x,y,w,h,c):
        for yy in range(y,min(y+h,N)):
            for xx in range(x,min(x+w,N)):
                if 0<=xx<N and 0<=yy<N: m[yy][xx]=c
    # Stage one has the characteristic regularly spaced brick formations.
    for x in (2,6,10,14,18,22):
        for y in (2,8,14): block(x,y,2,4,'B')
    for x in (2,6,18,22): block(x,20,2,2,'B')
    block(10,20,2,2,'B'); block(14,20,2,2,'B')
    if stage%4 == 2:
        for x in (4,8,16,20): block(x,10,2,2,'S')
        block(0,15,4,2,'W'); block(22,15,4,2,'W')
    elif stage%4 == 3:
        for x in (0,4,8,16,20,24): block(x,11,2,3,'T')
        block(11,7,4,2,'W')
    elif stage%4 == 0:
        for x in (0,4,8,16,20,24): block(x,12,2,2,'I')
        block(8,6,2,2,'S'); block(16,6,2,2,'S')
    # Eagle and its three-sided wall; ensure paths around player spawn are open.
    for y in (23,24,25):
        for x in (11,14): m[y][x]='B'
    for x in range(11,15): m[23][x]='B'
    for y in range(24,26):
        for x in (12,13): m[y][x]='E'
    for x in (0,12,24):
        for yy in (0,1):
            for xx in (x,x+1): m[yy][xx]=' '
    for x in (8,16):
        for yy in (24,25):
            for xx in (x,x+1): m[yy][xx]=' '
    return m

class Tank:
    def __init__(self,x,y,side,kind=0,player=0,armored=False):
        self.x=float(x); self.y=float(y); self.side=side; self.kind=kind; self.player=player
        self.d=0 if side=='p' else 2; self.hp=4 if armored else 1
        self.cool=0; self.turn=random.randint(25,90); self.inv=150 if side=='p' else 0
        # Enemies materialize through the four spawn frames before they appear.
        self.spawn_ticks=ENEMY_SPAWN_TICKS+1 if side=='e' else 0
        self.star=0; self.frame=0; self.moving=False; self.flash=False
    def box(self,x=None,y=None): return pygame.Rect(round(self.x if x is None else x),round(self.y if y is None else y),16,16)
    @property
    def speed(self): return (1.05 if self.side=='p' else [0.55,0.90,0.65,0.48][self.kind])

class Bullet:
    def __init__(self,t):
        dx,dy=DIRS[t.d]; self.x=t.x+8+dx*9; self.y=t.y+8+dy*9
        self.d=t.d; self.side=t.side; self.owner=t
        self.speed=3.2 if t.side=='p' and t.star>=1 else 2.5
        self.power=2 if t.side=='p' and t.star>=3 else 1
    def box(self): return pygame.Rect(round(self.x-2),round(self.y-2),4,4)

state='title'; menu=1; stage=1; players=[]; enemies=[]; bullets=[]; effects=[]
levelmap=[]; remaining=20; spawned=0; spawn_timer=0; tick=0; score=[0,0]
lives=[3,3]; player_count=1; gameover_timer=0; transition=0; freeze=0; shovel=0
powerup=None; power_timer=0; base_alive=True; last_keys={}; stage_message=0; scores=[]
hi_score=20000; kills=[[0]*4 for _ in range(2)]; title_idle=0; score_timer=0; demo_timer=0; intro_open=0; intro_timer=0

KEYS=[{'up':pygame.K_w,'left':pygame.K_a,'down':pygame.K_s,'right':pygame.K_d,'fire':pygame.K_j},
      {'up':pygame.K_UP,'left':pygame.K_LEFT,'down':pygame.K_DOWN,'right':pygame.K_RIGHT,'fire':pygame.K_RCTRL}]
def down(key): return pygame.key.get_pressed()[key]
def pressed(key):
    v=down(key); old=last_keys.get(key,False); last_keys[key]=v
    return v and not old

def new_game(count):
    global player_count,stage,lives,score,state,intro_open,intro_timer
    player_count=count; stage=1; lives=[3,3]; score=[0,0]; state='intro'; intro_open=0; intro_timer=0; start_stage(); sounds.game_start.play()

def start_stage():
    global levelmap,players,enemies,bullets,effects,remaining,spawned,spawn_timer,transition,freeze,shovel,powerup,base_alive,stage_message,kills
    levelmap=make_map(stage); players=[]; enemies=[]; bullets=[]; effects=[]; kills=[[0]*4 for _ in range(2)]
    remaining=20; spawned=0; spawn_timer=90; transition=0; freeze=0; shovel=0; powerup=None; base_alive=True; stage_message=120; scores=[]
    for i in range(player_count):
        if lives[i]>0: players.append(Tank(8*8 if i==0 else 16*8,24*8,'p',player=i))

def cells(r):
    for y in range(max(0,r.top//8), min(N-1,(r.bottom-1)//8)+1):
        for x in range(max(0,r.left//8),min(N-1,(r.right-1)//8)+1): yield x,y

def blocked(t,x,y):
    r=t.box(x,y)
    if r.left<0 or r.top<0 or r.right>BOARD or r.bottom>BOARD: return True
    if any(levelmap[cy][cx] in 'BSWE' for cx,cy in cells(r)): return True
    return any(o is not t and o.spawn_ticks==0 and r.colliderect(o.box()) for o in players+enemies)

def move(t):
    dx,dy=DIRS[t.d]; speed=t.speed
    # Gentle alignment to the 8 pixel grid when changing corridors.
    x,y=t.x+dx*speed,t.y+dy*speed
    # Track animation follows a movement command, even when blocked.
    t.frame += speed
    if not blocked(t,x,y):
        t.x=x; t.y=y; t.moving=True
        return True
    t.moving=False; return False

def fire(t):
    active=sum(b.owner is t for b in bullets)
    limit=2 if t.side=='p' and t.star>=2 else 1
    if t.cool<=0 and active<limit:
        bullets.append(Bullet(t)); t.cool=18 if t.side=='p' else 65
        if t.side=='p': sounds.shoot.play()

def spawn_enemy():
    global spawned,spawn_timer
    positions=[0,96,192]; random.shuffle(positions)
    for x in positions:
        test=pygame.Rect(x,0,16,16)
        if not any(test.colliderect(t.box()) for t in players+enemies):
            seq=[0,0,1,0,2,0,1,3,0,2,1,3,0,1,2,3,0,1,2,3]
            kind=seq[spawned]; t=Tank(x,0,'e',kind,armored=kind==3); t.flash=spawned in (3,10,17)
            enemies.append(t); spawned+=1; spawn_timer=105; return
    spawn_timer=20

def explode(x,y,kind='small'): effects.append([x,y,18,kind])
def kill_player(t):
    if t not in players: return
    players.remove(t); explode(t.x-8,t.y-8,'big'); sounds.player_explode.play(); lives[t.player]-=1
    if lives[t.player]>0:
        n=Tank(64 if t.player==0 else 128,192,'p',player=t.player)
        players.append(n)

def destroy_enemy(t,owner=None,play_sound=True):
    global remaining,powerup,power_timer,hi_score,scores
    if t not in enemies: return
    enemies.remove(t); remaining-=1; explode(t.x-8,t.y-8,'big')
    if play_sound: sounds.enemy_explode.play()
    if owner and owner.side=='p':
        score[owner.player]+=(t.kind+1)*100
        kills[owner.player][t.kind]+=1
        hi_score=max(hi_score,score[owner.player])
        scores.append([t.x+8,t.y+8,t.kind,60])
    if t.flash:
        sounds.power_up_spawn.play()
        powerup=[random.randrange(1,24)*8,random.randrange(2,22)*8,random.randrange(6)]; power_timer=600

def activate(t,kind,x=None,y=None):
    global freeze,shovel,levelmap,scores
    if x is None: x=t.x+8
    if y is None: y=t.y+8
    if kind==0: t.inv=600                 # helmet
    elif kind==1: freeze=600              # clock
    elif kind==2:                        # shovel
        shovel=900
        for y in (23,24,25):
            for x in (11,14): levelmap[y][x]='S'
        for x in range(11,15): levelmap[23][x]='S'
    elif kind==3: t.star=min(3,t.star+1)  # star
    elif kind==4:                        # grenade
        targets=enemies[:]
        for e in targets: destroy_enemy(e,t,play_sound=False)
        if targets: sounds.enemy_explode.play()
    else:                                # tank
        lives[t.player]+=1
    if kind==5:
        sounds.consume_extra_life.play()
    else:
        sounds.consume_power_up.play()
    scores.append([x,y,4,60])

def update_bullets():
    global base_alive
    for b in bullets[:]:
        if b not in bullets: continue
        dx,dy=DIRS[b.d]; removed=False
        for _ in range(math.ceil(b.speed)):
            b.x+=dx*b.speed/math.ceil(b.speed); b.y+=dy*b.speed/math.ceil(b.speed); r=b.box()
            if r.right<=0 or r.left>=BOARD or r.bottom<=0 or r.top>=BOARD:
                explode(b.x-8,b.y-8,'small')
                if b.side=='p': sounds.bullet_hit_wall.play()
                removed=True; break
            for other in bullets[:]:
                if other is not b and other.side!=b.side and r.colliderect(other.box()):
                    if other in bullets: bullets.remove(other)
                    explode(b.x-8,b.y-8,'small'); removed=True; break
            if removed: break
            hits=[(x,y) for x,y in cells(r) if levelmap[y][x] in 'BSE']
            if hits:
                destroyed_base=False
                steel_blocked=False
                wall_destroyed=False
                for x,y in hits:
                    tile=levelmap[y][x]
                    if tile=='B' or (tile=='S' and b.power==2):
                        levelmap[y][x]=' '; wall_destroyed=True
                    elif tile=='S':
                        steel_blocked=True
                    if tile=='E' and base_alive: base_alive=False; destroyed_base=True
                explode(b.x-8,b.y-8,'small')
                if b.side=='p' and wall_destroyed: sounds.destroy_wall.play()
                elif b.side=='p' and steel_blocked: sounds.bullet_hit_wall.play()
                if destroyed_base:
                    explode(88,184,'big')
                removed=True; break
            targets=enemies[:] if b.side=='p' else players[:]
            for t in targets:
                if t.spawn_ticks>0: continue
                if r.colliderect(t.box()):
                    killed=False
                    if t.inv<=0:
                        t.hp-=1
                        if t.side=='e' and t.hp<=0:
                            destroy_enemy(t,b.owner); killed=True
                        elif t.side=='p':
                            kill_player(t); killed=True
                    if b.side=='p' and t.side=='e' and not killed:
                        sounds.bullet_hit_wall.play()
                    explode(b.x-8,b.y-8,'small'); removed=True; break
            if removed: break
        if removed and b in bullets: bullets.remove(b)

def update():
    global state,menu,tick,spawn_timer,transition,stage,freeze,shovel,powerup,power_timer,gameover_timer,stage_message,title_idle,score_timer,demo_timer,intro_open,intro_timer
    tick+=1
    if state=='title':
        title_idle+=1
        if pressed(pygame.K_UP) or pressed(pygame.K_DOWN): menu=3-menu; title_idle=0
        if pressed(pygame.K_1): title_idle=0; new_game(1)
        elif pressed(pygame.K_2): title_idle=0; new_game(2)
        elif pressed(pygame.K_RETURN): title_idle=0; new_game(menu)
        elif title_idle>=900: state='demo'; demo_timer=600; title_idle=0
        return
    if state=='demo':
        demo_timer-=1
        if demo_timer<=0 or pressed(pygame.K_RETURN) or pressed(pygame.K_ESCAPE): state='title'; title_idle=0
        return
    if state=='score':
        score_timer-=1
        if score_timer<=0 or pressed(pygame.K_RETURN):
            stage+=1; state='intro'; intro_open=0; intro_timer=0; start_stage(); sounds.game_start.play()
        return
    if state=='over':
        gameover_timer-=1
        if gameover_timer<=0 or pressed(pygame.K_RETURN): state='title'; title_idle=0
        return
    if state=='intro':
        intro_timer += 1
        if intro_timer < 120:
            intro_open = 0
        elif intro_timer < 180:
            intro_open = int(LOGICAL_HEIGHT//2 * (intro_timer - 120) / 60)
        else:
            state='play'
        return
    if pressed(pygame.K_ESCAPE): state='title'; return
    if pressed(pygame.K_p):
        if state == 'play':
            state = 'pause'; sounds.pause.play()
        elif state == 'pause':
            state = 'play'
    if state == 'pause': return
    if stage_message>0: stage_message-=1; return
    if freeze>0: freeze-=1
    if shovel>0:
        shovel-=1
        if shovel==0:
            for y in (23,24,25):
                for x in (11,14):
                    if levelmap[y][x]=='S': levelmap[y][x]='B'
            for x in range(11,15):
                if levelmap[23][x]=='S': levelmap[23][x]='B'
    if powerup:
        power_timer-=1
        if power_timer<=0: powerup=None
    moving=False
    for t in players[:]:
        t.inv=max(0,t.inv-1); t.cool=max(0,t.cool-1)
        k=KEYS[t.player]
        for name,d in [('up',0),('left',1),('down',2),('right',3)]:
            if down(k[name]):
                if t.d!=d:
                    if d in (0,2): t.x=round(t.x/8)*8
                    else: t.y=round(t.y/8)*8
                t.d=d
                move(t)
                moving=True
                break
        if down(k['fire']): fire(t)
        if powerup and t.box().colliderect(pygame.Rect(powerup[0],powerup[1],16,16)):
            activate(t,powerup[2],powerup[0]+8,powerup[1]+8); powerup=None
    if moving:
        if sounds.player_move.get_num_channels() == 0:
            sounds.player_move.play()
    else:
        sounds.player_move.stop()
    if spawned<20 and len(enemies)<4:
        spawn_timer-=1
        if spawn_timer<=0: spawn_enemy()
    enemy_active=False
    for t in enemies[:]:
        t.inv=max(0,t.inv-1); t.cool=max(0,t.cool-1)
        if t.spawn_ticks>0:
            t.spawn_ticks-=1
            continue
        enemy_active=True
        if freeze: continue
        t.turn-=1
        if t.turn<=0:
            t.d=random.choices([0,1,2,3],[1,2,5,2])[0]; t.turn=random.randint(25,100)
        if not move(t):
            t.d=random.randrange(4); t.turn=random.randint(20,70)
        if random.random()<0.025: fire(t)
    if enemy_active:
        if sounds.enemy_move.get_num_channels() == 0:
            sounds.enemy_move.play(loops=-1)
    else:
        sounds.enemy_move.stop()
    update_bullets()
    for e in effects[:]:
        e[2]-=1
        if e[2]<=0: effects.remove(e)
    for s in scores[:]:
        s[3]-=1
        if s[3]<=0: scores.remove(s)
    if not base_alive or not players:
        state='over'; gameover_timer=240
    elif remaining==0:
        transition+=1
        if transition>300: state='score'; score_timer=420

def draw_title():
    # Reference art is displayed at twice its source size on the logical canvas.
    screen.surface.blit(reference_screens['title'], (0,0))
    # Replace the printed score and the selection cursor with live values.
    pygame.draw.rect(screen.surface, BLACK, (26,42,310,24))
    text('1-  %06d  HI- %06d' % (score[0], hi_score), 34, 47, 19)
    pygame.draw.rect(screen.surface, BLACK, (124,260,36,76))
    screen.surface.blit(tanks['p1',0,3,(tick//16)%2],(128,264+(menu-1)*32))

def draw_score():
    screen.fill(BLACK)
    text('HI-SCORE', 130, 47, 20, (220,70,43))
    text('%06d' % hi_score, 300, 47, 20, (245,184,48))
    text('STAGE  %d' % stage, 190, 79, 19)
    text('1-PLAYER', 50, 112, 19, (220,70,43))
    text('%d' % score[0], 155, 145, 19, (245,184,48))
    if player_count==2:
        text('2P %d' % score[1], 315, 145, 16, (245,184,48))
    for kind in range(4):
        y=190+kind*48
        text('%d PTS' % (kills[0][kind]*(kind+1)*100), 96, y, 18)
        text('%d' % kills[0][kind], 210, y, 18)
        text('<', 229, y, 18)
        screen.surface.blit(tanks['enemy',kind,0,0], (244,y-3))
        if player_count==2:
            text('%d' % kills[1][kind], 290, y, 18)
    pygame.draw.line(screen.surface, WHITE, (185,365), (320,365), 2)
    text('TOTAL  %d' % sum(kills[0]), 96, 373, 18)
    if player_count==2: text('%d' % sum(kills[1]), 290, 373, 18)

def draw_sidebar():
    # Crop the tiny original-style sidebar symbols from the supplied demo image.
    ref = reference_screens['demo']
    def symbol(source, pos):
        x,y,w,h = source
        screen.surface.blit(ref, pos, pygame.Rect(x*2,y*2,w*2,h*2))
    for i in range(max(0, 20-spawned)):
        symbol((232,25,8,7), (464+(i%2)*16, 50+(i//2)*16))
    symbol((232,136,16,8), (464,272))
    symbol((232,144,8,8), (464,288))
    text(str(max(0,lives[0]-1)), 480, 288, 24, BLACK)
    if player_count == 2:
        symbol((232,160,16,8), (464,320))
        symbol((232,168,8,8), (464,336))
        text(str(max(0,lives[1]-1)), 480, 336, 24, BLACK)
    symbol((232,184,16,15), (464,368))
    text(str(stage), 464, 400, 24, BLACK)

def draw_scene():
    screen.fill((102,102,102))
    if state=='title':
        draw_title()
        return
    if state=='demo':
        screen.surface.blit(reference_screens['demo'], (0,0))
        return
    if state=='over':
        screen.surface.blit(reference_screens['gameover'], (0,0))
        return
    if state=='score':
        draw_score()
        return
    pygame.draw.rect(screen.surface,BLACK,(OX,OY,BOARD*S,BOARD*S))
    for y,row in enumerate(levelmap):
        for x,c in enumerate(row):
            if c=='B': blit(brick,x*8,y*8)
            elif c=='S': blit(steel,x*8,y*8)
            elif c=='W': blit(water[(tick//20)%2],x*8,y*8)
            elif c=='I': blit(ice,x*8,y*8)
    blit(eagle,12*8,24*8)
    if not base_alive: pygame.draw.line(screen.surface,(255,80,50),(OX+192,OY+384),(OX+224,OY+416),4)
    for t in players+enemies:
        if t.side=='e' and t.spawn_ticks>0:
            frame=min(ENEMY_SPAWN_FRAMES-1,(ENEMY_SPAWN_TICKS-t.spawn_ticks)//9)
            blit(enemy_spawn[frame],t.x,t.y)
            continue
        color=('p1' if t.player==0 else 'p2') if t.side=='p' else ('red' if t.flash and (tick//8)%2 else 'enemy')
        typ=min(3,t.star if t.side=='p' else t.kind)
        blit(tanks[color,typ,t.d,int(t.frame / 3) % 2],t.x,t.y)
        if t.side=='p' and t.inv>0: blit(shield[(tick//8)%2],t.x,t.y)
    for b in bullets: blit(bulletsprites[b.d], b.x-4, b.y-4)
    for x,y,n,kind in effects:
        if kind=='big':
            frame = min(1, (18-n) // 6)  # 0..1 over the effect lifetime
            blit(big_explosions[frame], x, y)
        else:
            frame = min(2, (18-n) // 3)  # 0..2 over the effect lifetime
            blit(bullet_explosions[frame], x, y)
    for sx,sy,svalue,stimer in scores:
        blit(score_sprites[svalue],sx-8,sy-8)
    for y,row in enumerate(levelmap):
        for x,c in enumerate(row):
            if c=='T': blit(tree,x*8,y*8)
    if powerup and (tick//8)%2 == 0: blit(bonusicons[powerup[2]],powerup[0],powerup[1])
    draw_sidebar()
    text('1P %06d'%score[0],35,5,18,WHITE)
    if player_count==2: text('2P %06d'%score[1],210,5,18,WHITE)
    if state=='pause' and (tick//20)%2==0: text('PAUSE',195,230,30,(255,0,0))
    elif state=='over': text('GAME OVER',150,218,42,(255,80,60))
    if state=='intro':
        top_h = LOGICAL_HEIGHT//2 - intro_open
        pygame.draw.rect(screen.surface, (128,128,128), (0, 0, LOGICAL_WIDTH, top_h))
        pygame.draw.rect(screen.surface, (128,128,128), (0, LOGICAL_HEIGHT-top_h, LOGICAL_WIDTH, top_h))
        if intro_timer < 120:
            text('STAGE %d' % stage, 210, 240, 30, BLACK)

def draw():
    # Draw at the original logical resolution, then enlarge the whole frame
    # with nearest-neighbour scaling to preserve crisp pixel art.
    display_surface = screen.surface
    screen.surface = canvas
    try:
        draw_scene()
    finally:
        screen.surface = display_surface
    pygame.transform.scale(canvas, (WIDTH, HEIGHT), display_surface)

pgzrun.go()
