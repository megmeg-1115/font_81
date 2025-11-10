# roulette_38/main.py
import math
import random
import pygame

WIDTH, HEIGHT = 560, 660   # わずかに縮小して安定表示
FPS = 60

WHEEL_ORDER = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
    5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26
]
RED_NUMBERS = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}

def number_color(n):
    if n == 0:
        return "green"
    return "red" if n in RED_NUMBERS else "black"

def jp_font(size):
    path = pygame.font.match_font('meiryo,ms gothic,arial unicode ms')
    return pygame.font.Font(path, size)

def blit_text_with_outline(surf, text, font, center, color=(255,255,255), outline=(0,0,0)):
    base = font.render(text, True, color)
    offs = [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
    for dx,dy in offs:
        o = font.render(text, True, outline)
        surf.blit(o, o.get_rect(center=(center[0]+dx, center[1]+dy)))
    surf.blit(base, base.get_rect(center=center))

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Roulette")
        self.clock = pygame.time.Clock()

        self.FONT  = jp_font(17)
        self.SMALL = jp_font(13)
        self.BIG   = jp_font(25)

        self.center   = (WIDTH // 2, HEIGHT // 2 - 56)
        self.outer_r  = 210
        self.inner_r  = 120
        self.slice_angle = 2 * math.pi / len(WHEEL_ORDER)

        self.state = "ready"
        self.angle = 0.0
        self.angular_vel = 0.0

        self.selected_number = 7
        self.selected_color  = "none"
        self.credits = 100
        self.last_result = None
        self.message = "番号は0〜36を数字入力。Backspaceで修正、Enterで確定。色はCで切替、SPACEでスピン。"
        self.num_input = ""
        self.show_num_input = False
        self.result_timer = 0

    # 背景
    def draw_background(self):
        cx, cy = self.center
        max_r = max(WIDTH, HEIGHT)
        for r in range(max_r, 0, -12):
            t = r / max_r
            col = (
                int(12 + 10 * t),
                int(80 + 40 * (1 - t)),
                int(30 + 20 * t)
            )
            pygame.draw.circle(self.screen, col, (cx, cy+12), r)
        grid = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        grid.set_alpha(25)
        for x in range(0, WIDTH, 20):
            pygame.draw.line(grid, (20,40,25,30), (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, 20):
            pygame.draw.line(grid, (20,40,25,30), (0, y), (WIDTH, y))
        self.screen.blit(grid, (0,0))

    # HUDパネル
    def draw_hud_panel(self):
        panel_h = 110
        panel_y = HEIGHT - panel_h - 20
        rect = pygame.Rect(12, panel_y, WIDTH - 24, panel_h)
        panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        panel.fill((0,0,0,110))
        self.screen.blit(panel, rect.topleft)
        pygame.draw.rect(self.screen, (210,180,60), rect, 2)
        return rect

    def angle_to_number(self, ang):
        rel = (-math.pi/2 - ang) % (2*math.pi)
        idx = int(round(rel / self.slice_angle)) % len(WHEEL_ORDER)
        return WHEEL_ORDER[idx], idx

    # ルーレット描画
    def draw_wheel(self):
        for i, num in enumerate(WHEEL_ORDER):
            start = self.angle + i * self.slice_angle
            end   = start + self.slice_angle
            col = number_color(num)
            color = (195,40,40) if col=="red" else (18,18,18) if col=="black" else (12,110,35)
            pts = [self.center]
            for k in range(4):
                t = start + (end - start) * (k / 3)
                x = self.center[0] + self.outer_r * math.cos(t)
                y = self.center[1] + self.outer_r * math.sin(t)
                pts.append((x, y))
            pygame.draw.polygon(self.screen, color, pts)

        pygame.draw.circle(self.screen, (212,180,64), self.center, self.outer_r, 8)
        pygame.draw.circle(self.screen, (232,232,232), self.center, self.inner_r)

        for i, num in enumerate(WHEEL_ORDER):
            mid = self.angle + (i + 0.5) * self.slice_angle
            rx = self.center[0] + (self.inner_r + 38) * math.cos(mid)
            ry = self.center[1] + (self.inner_r + 38) * math.sin(mid)
            blit_text_with_outline(self.screen, str(num), self.SMALL, (rx, ry))

        px, py = self.center[0], self.center[1] - self.outer_r - 10
        tri = [(px - 12, py), (px + 12, py), (px, py + 24)]
        pygame.draw.polygon(self.screen, (245,220,90), tri)
        pygame.draw.polygon(self.screen, (90,70,20), tri, 2)

    # UI
    def draw_ui(self):
        title = self.BIG.render("ROULETTE", True, (250,230,120))
        self.screen.blit(title, title.get_rect(center=(WIDTH//2, 28)))
        pygame.draw.line(self.screen, (210,180,60), (40,50), (WIDTH-40,50), 2)
        self.screen.blit(self.FONT.render(f"ポイント: {self.credits}", True, (240,240,240)), (20,58))

        hud = self.draw_hud_panel()
        x0, y0 = hud.x + 12, hud.y + 8
        disp = self.num_input if (self.show_num_input and self.num_input != "") else str(self.selected_number)
        self.screen.blit(self.FONT.render(f"番号予想: {disp}（数字入力/Enter確定）", True, (245,245,245)), (x0, y0))
        color_label = {"none": "なし", "red": "赤", "black": "黒"}[self.selected_color]
        self.screen.blit(self.FONT.render(f"色予想: {color_label}（Cで切替）", True, (245,245,245)), (x0, y0+24))

        guide = ("SPACEでスピン。番号・色は各10ポイント消費。" if self.state=="ready"
                 else "回転中…" if self.state=="spinning"
                 else "Enterで次へ。Rでリスタート。")
        self.screen.blit(self.SMALL.render(guide, True, (230,230,230)), (x0, y0+45))
        self.screen.blit(self.SMALL.render(self.message, True, (230,230,230)), (x0, y0+66))

        if self.last_result is not None:
            n = self.last_result
            label = {"green":"緑","red":"赤","black":"黒"}[number_color(n)]
            rt = self.FONT.render(f"結果: {n}（{label}）", True, (250,230,120))
            self.screen.blit(rt, (WIDTH - rt.get_width() - 20, 58))

    # ロジック
    def start_spin(self):
        need = (10 if self.selected_number is not None else 0) + (10 if self.selected_color!="none" else 0)
        if need==0:
            self.message="番号か色を選んでください。"
            return
        if self.credits<need:
            self.message="ポイント不足です。Rで再開。"
            return
        self.credits-=need
        self.state="spinning"
        self.angular_vel=random.uniform(0.55,0.75)
        self.angle+=random.uniform(0,2*math.pi)
        self.message="回転中…"

    def update_spin(self):
        if self.state!="spinning": return
        self.angle+=self.angular_vel
        self.angular_vel*=0.992
        if self.angular_vel<0.01:
            _, idx=self.angle_to_number(self.angle)
            self.angle=(-math.pi/2 - idx*self.slice_angle)%(2*math.pi)
            num,_=self.angle_to_number(self.angle)
            self.last_result=num
            win=0
            if self.selected_color!="none" and number_color(num)==self.selected_color: win+=20
            if num==self.selected_number: win+=360
            if win>0:
                self.credits+=win
                self.message=f"的中！払戻 {win} ポイント"
            else:
                self.message="はずれ…"
            self.state="result"

    def commit_number_input(self):
        if not self.num_input: return
        try: v=int(self.num_input)
        except ValueError:
            self.message="番号は0〜36で入力。"; self.num_input=""; return
        if 0<=v<=36:
            self.selected_number=v
            self.message=f"番号を {v} に設定。"
        else:
            self.message="番号は0〜36で入力。"
        self.num_input=""

    def handle_ready_key(self,key):
        if pygame.K_0<=key<=pygame.K_9:
            d=key-pygame.K_0
            self.show_num_input=True
            if len(self.num_input)<2: self.num_input+=str(d)
            return
        if key==pygame.K_BACKSPACE and self.num_input: self.num_input=self.num_input[:-1]; return
        if key==pygame.K_RETURN: self.commit_number_input(); return
        if key==pygame.K_LEFT: self.selected_number=(self.selected_number-1)%37
        elif key==pygame.K_RIGHT: self.selected_number=(self.selected_number+1)%37
        elif key==pygame.K_c:
            self.selected_color={"none":"red","red":"black","black":"none"}[self.selected_color]
        elif key==pygame.K_SPACE:
            if self.num_input: self.commit_number_input()
            self.start_spin()

    def handle_input(self,event):
        if event.type==pygame.KEYDOWN:
            if self.state=="ready": self.handle_ready_key(event.key)
            elif self.state=="result":
                if event.key==pygame.K_RETURN:
                    self.state="ready"; self.message="番号入力で賭け直し可能。"
                elif event.key==pygame.K_r:
                    self.credits=100; self.state="ready"; self.message="リスタートしました。"

    def run(self):
        running=True
        while running:
            for e in pygame.event.get():
                if e.type==pygame.QUIT: running=False
                else: self.handle_input(e)
            self.update_spin()
            self.draw_background(); self.draw_wheel(); self.draw_ui()
            pygame.display.flip(); self.clock.tick(FPS)
        pygame.quit()

if __name__=="__main__":
    Game().run()
