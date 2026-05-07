import tkinter as tk
import random

# ── 主題色彩 ───────────────────────────────────────────
BG       = '#0d0d1f'   # 深夜藍底色
BG2      = '#1a1a38'   # 稍淺的區塊底色
REEL_BG  = '#12122a'   # 捲軸背景
BORDER   = '#3a3a80'   # 一般邊框
GOLD     = '#ffd700'   # 金色
SILVER   = '#b0b0c8'   # 銀色
SPIN_RED = '#cc2222'   # SPIN 按鈕
SPIN_HOV = '#ff3333'   # SPIN hover

# ── 6 種符號 ───────────────────────────────────────────
SYMBOLS = [
    {'char': '♥', 'name': '愛心',  'weight': 30, 'pay3':  6, 'pay2': 2, 'fg': '#ff5555'},
    {'char': '♣', 'name': '草花',  'weight': 25, 'pay3': 10, 'pay2': 0, 'fg': '#55ff88'},
    {'char': '♪', 'name': '音符',  'weight': 18, 'pay3': 18, 'pay2': 0, 'fg': '#ffff55'},
    {'char': '★', 'name': '明星',  'weight': 12, 'pay3': 35, 'pay2': 0, 'fg': '#ff66ff'},
    {'char': '♦', 'name': '鑽石',  'weight':  8, 'pay3': 70, 'pay2': 0, 'fg': '#55ffff'},
    {'char': '7', 'name': '幸運7', 'weight':  4, 'pay3':  0, 'pay2': 8, 'fg': '#ffaa00'},
]
WEIGHTS      = [s['weight'] for s in SYMBOLS]
JACKPOT_SEED = 1000
BET_OPTIONS  = [5, 10, 25, 50, 100]

LOSE_MSGS = ['沒中... 再來！', '差一點！', '運氣在下次！', '繼續加油！', '快中了，感覺到了！']


class SlotMachineApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title('🎰 MEGA SLOTS')
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        # 遊戲狀態
        self.credits  = 1000
        self.jackpot  = JACKPOT_SEED
        self.bet_idx  = 1        # 預設下注 10
        self.spins    = 0
        self.max_win  = 0
        self.spinning = False
        self.reel_sym = [0, 0, 0]   # 目前捲軸符號

        self._build_ui()
        self._refresh()

    # ── UI 建構 ────────────────────────────────────────
    def _build_ui(self):
        root = self.root

        # ── 標題 ──
        tk.Label(root, text='♠  ♥   M E G A   S L O T S   ♦  ♣',
                 font=('Consolas', 17, 'bold'), fg=GOLD, bg=BG
                 ).pack(pady=(18, 4))

        # ── JACKPOT 條 ──
        jp_frame = tk.Frame(root, bg='#2a1a00', bd=2, relief='ridge')
        jp_frame.pack(fill='x', padx=24, pady=4)
        tk.Label(jp_frame, text='🏆  JACKPOT 獎池',
                 font=('Arial', 11), fg='#ffcc44', bg='#2a1a00').pack(side='left', padx=12, pady=4)
        self.jp_var = tk.StringVar()
        tk.Label(jp_frame, textvariable=self.jp_var,
                 font=('Arial', 15, 'bold'), fg=GOLD, bg='#2a1a00').pack(side='right', padx=12)

        # ── 三個捲軸 ──
        reels_wrap = tk.Frame(root, bg=BG)
        reels_wrap.pack(pady=12)

        self.reel_frames = []
        self.reel_labels = []
        for i in range(3):
            frame = tk.Frame(reels_wrap, bg=REEL_BG, bd=3, relief='ridge',
                             highlightbackground=BORDER, highlightthickness=2,
                             width=112, height=112)
            frame.grid(row=0, column=i, padx=10)
            frame.pack_propagate(False)

            lbl = tk.Label(frame, text='?', font=('Arial', 64, 'bold'),
                           fg=GOLD, bg=REEL_BG, width=2)
            lbl.pack(expand=True)

            self.reel_frames.append(frame)
            self.reel_labels.append(lbl)

        # ── 訊息區 ──
        msg_frame = tk.Frame(root, bg=BG2, bd=2, relief='sunken')
        msg_frame.pack(fill='x', padx=24, pady=6)
        self.msg_var = tk.StringVar(value='歡迎光臨！按 SPIN 開始！')
        self.msg_lbl = tk.Label(msg_frame, textvariable=self.msg_var,
                                font=('Arial', 13, 'bold'), fg=GOLD, bg=BG2,
                                height=2, width=36)
        self.msg_lbl.pack()

        # ── 硬幣 / 統計 ──
        stats = tk.Frame(root, bg=BG)
        stats.pack(fill='x', padx=24, pady=2)
        self.credits_var = tk.StringVar()
        tk.Label(stats, textvariable=self.credits_var,
                 font=('Arial', 13, 'bold'), fg='#44ff88', bg=BG).pack(side='left')
        self.spins_var = tk.StringVar()
        tk.Label(stats, textvariable=self.spins_var,
                 font=('Arial', 11), fg=SILVER, bg=BG).pack(side='right')

        # ── 下注控制 ──
        bet_row = tk.Frame(root, bg=BG)
        bet_row.pack(fill='x', padx=24, pady=6)

        btn_kw = dict(font=('Arial', 13, 'bold'), bg='#2a2a60', fg='white',
                      relief='raised', bd=2, activebackground='#4444aa',
                      cursor='hand2', width=3)
        tk.Label(bet_row, text='下注：', font=('Arial', 12), fg=SILVER, bg=BG).pack(side='left')
        tk.Button(bet_row, text='−', command=self._bet_down, **btn_kw).pack(side='left', padx=4)
        self.bet_var = tk.StringVar()
        tk.Label(bet_row, textvariable=self.bet_var,
                 font=('Arial', 14, 'bold'), fg='#ffaa00', bg=BG, width=5).pack(side='left')
        tk.Button(bet_row, text='+', command=self._bet_up, **btn_kw).pack(side='left', padx=4)

        tk.Button(bet_row, text='最大', command=self._bet_max,
                  font=('Arial', 10, 'bold'), bg='#442200', fg='#ffaa00',
                  relief='raised', bd=2, cursor='hand2',
                  activebackground='#664400').pack(side='left', padx=8)

        tk.Button(bet_row, text='賠率表', command=self._show_paytable,
                  font=('Arial', 10), bg='#222244', fg=SILVER,
                  relief='raised', bd=2, cursor='hand2',
                  activebackground='#333366').pack(side='right')

        # ── SPIN 按鈕 ──
        self.spin_btn = tk.Button(root, text='🎰   S P I N   🎰',
                                  command=self._do_spin,
                                  font=('Arial', 18, 'bold'),
                                  bg=SPIN_RED, fg='white',
                                  activebackground=SPIN_HOV,
                                  relief='raised', bd=4,
                                  cursor='hand2', pady=10)
        self.spin_btn.pack(fill='x', padx=24, pady=(6, 18))

        # 鍵盤快捷鍵
        root.bind('<space>', lambda e: self._do_spin())
        root.bind('<Return>', lambda e: self._do_spin())

    # ── 顯示更新 ──────────────────────────────────────
    def _refresh(self):
        self.jp_var.set(f'💰  {self.jackpot:,}  硬幣')
        self.credits_var.set(f'硬幣：{self.credits:,}')
        self.spins_var.set(f'已轉 {self.spins} 次  |  最高贏 {self.max_win:,}')
        self.bet_var.set(str(BET_OPTIONS[self.bet_idx]))

    def _set_reel(self, i, sym_idx):
        s = SYMBOLS[sym_idx]
        self.reel_labels[i].config(text=s['char'], fg=s['fg'])
        self.reel_sym[i] = sym_idx

    # ── 下注控制 ──────────────────────────────────────
    def _bet_down(self):
        if not self.spinning:
            self.bet_idx = max(0, self.bet_idx - 1)
            self._refresh()

    def _bet_up(self):
        if not self.spinning:
            self.bet_idx = min(len(BET_OPTIONS) - 1, self.bet_idx + 1)
            self._refresh()

    def _bet_max(self):
        if not self.spinning:
            self.bet_idx = len(BET_OPTIONS) - 1
            self._refresh()

    # ── SPIN 主流程 ───────────────────────────────────
    def _do_spin(self):
        if self.spinning:
            return
        bet = BET_OPTIONS[self.bet_idx]
        if self.credits < bet:
            self.msg_var.set('❌  硬幣不足！')
            self.msg_lbl.config(fg='#ff4444')
            return

        self.spinning = True
        self.spin_btn.config(state='disabled', bg='#555555')
        self.msg_var.set('旋轉中...')
        self.msg_lbl.config(fg=SILVER)

        self.credits -= bet
        self.jackpot += max(1, int(bet * 0.05))
        self.spins   += 1
        self._refresh()

        result = random.choices(range(len(SYMBOLS)), weights=WEIGHTS, k=3)
        # 各捲軸停止的 frame：16 / 22 / 28，total = 29
        self._animate(0, result, 29, [16, 22, 28])

    def _animate(self, frame, result, total, stop_at):
        for i in range(3):
            if frame < stop_at[i]:
                self._set_reel(i, random.randrange(len(SYMBOLS)))
            elif frame == stop_at[i]:
                self._set_reel(i, result[i])
                self._flash_reel(i, 3)   # 停止瞬間閃一下

        if frame < total:
            delay = 45 + frame * 5      # 逐漸減速
            self.root.after(delay, lambda: self._animate(frame + 1, result, total, stop_at))
        else:
            self.root.after(400, lambda: self._finish(result))

    def _flash_reel(self, i, times):
        colors = [GOLD, REEL_BG]
        self.reel_frames[i].config(bg=colors[times % 2],
                                   highlightbackground=GOLD if times % 2 == 0 else BORDER)
        self.reel_labels[i].config(bg=colors[times % 2])
        if times > 0:
            self.root.after(80, lambda: self._flash_reel(i, times - 1))

    def _finish(self, result):
        bet    = BET_OPTIONS[self.bet_idx]
        payout, message, wtype = self._calc_win(result, bet)

        if payout > 0:
            self.credits += payout
            self.max_win  = max(self.max_win, payout)
            if wtype == 'jackpot':
                self.jackpot = JACKPOT_SEED

        self._refresh()

        msg_fg = {'jackpot': '#ff4444', 'bigwin': '#44ff66',
                  'smallwin': '#44ffff', 'lose': '#777799'}.get(wtype, GOLD)
        self.msg_var.set(message)
        self.msg_lbl.config(fg=msg_fg)

        if wtype == 'jackpot':
            self._celebrate_jackpot(8)
        elif wtype == 'bigwin':
            self._celebrate_win(5)
        else:
            self._end_spin()

    def _end_spin(self):
        self.spinning = False
        self.spin_btn.config(state='normal', bg=SPIN_RED)
        if self.credits <= 0:
            self._game_over()

    # ── 勝利特效 ──────────────────────────────────────
    def _celebrate_jackpot(self, n):
        colors_a = ['#ff4444', '#ffdd00', '#ff4444', '#ffdd00']
        colors_b = [GOLD,      '#ff4444', GOLD,      '#ff4444']
        if n > 0:
            c = n % 4
            self.msg_lbl.config(fg=colors_a[c])
            for frame, lbl in zip(self.reel_frames, self.reel_labels):
                frame.config(bg=colors_b[c], highlightbackground=colors_a[c])
                lbl.config(bg=colors_b[c])
            self.root.after(200, lambda: self._celebrate_jackpot(n - 1))
        else:
            for i in range(3):
                self.reel_frames[i].config(bg=REEL_BG, highlightbackground=BORDER)
                self.reel_labels[i].config(bg=REEL_BG)
            self._end_spin()

    def _celebrate_win(self, n):
        fg = ['#44ff66', GOLD] * 4
        if n > 0:
            self.msg_lbl.config(fg=fg[n % 2])
            self.root.after(180, lambda: self._celebrate_win(n - 1))
        else:
            self._end_spin()

    # ── 賠率計算 ──────────────────────────────────────
    def _calc_win(self, reels, bet):
        a, b, c = reels
        if a == b == c:
            if a == 5:
                return self.jackpot, f'★  大 JACKPOT！贏得 {self.jackpot:,} 硬幣！  ★', 'jackpot'
            s   = SYMBOLS[a]
            pay = bet * s['pay3']
            return pay, f'三個{s["name"]}！× {s["pay3"]} = {pay:,} 硬幣！', 'bigwin'

        for idx in set(reels):
            if reels.count(idx) >= 2 and SYMBOLS[idx]['pay2'] > 0:
                s   = SYMBOLS[idx]
                pay = bet * s['pay2']
                return pay, f'兩個{s["name"]}！× {s["pay2"]} = {pay:,} 硬幣！', 'smallwin'

        return 0, random.choice(LOSE_MSGS), 'lose'

    # ── 遊戲結束 ──────────────────────────────────────
    def _game_over(self):
        win = tk.Toplevel(self.root)
        win.title('遊戲結束')
        win.configure(bg=BG)
        win.resizable(False, False)
        win.grab_set()

        tk.Label(win, text='遊戲結束！', font=('Arial', 18, 'bold'),
                 fg='#ff4444', bg=BG).pack(pady=(20, 4))
        tk.Label(win, text='硬幣全部用完了～', font=('Arial', 13),
                 fg=SILVER, bg=BG).pack()

        info = f'共轉了 {self.spins} 次\n最高單次贏 {self.max_win:,} 硬幣'
        tk.Label(win, text=info, font=('Arial', 12), fg=GOLD, bg=BG,
                 justify='center').pack(pady=12)

        btn_kw = dict(font=('Arial', 12, 'bold'), relief='raised', bd=2,
                      cursor='hand2', pady=4, padx=20)

        def restart():
            self.credits  = 1000
            self.jackpot  = JACKPOT_SEED
            self.spins    = 0
            self.max_win  = 0
            self.spinning = False
            self.spin_btn.config(state='normal', bg=SPIN_RED)
            for i in range(3):
                self.reel_labels[i].config(text='?', fg=GOLD)
            self.msg_var.set('重新開始！加油！')
            self.msg_lbl.config(fg=GOLD)
            self._refresh()
            win.destroy()

        tk.Button(win, text='重新開始', command=restart,
                  bg='#226622', fg='white', activebackground='#338833',
                  **btn_kw).pack(pady=4)
        tk.Button(win, text='離開遊戲', command=self.root.quit,
                  bg='#662222', fg='white', activebackground='#883333',
                  **btn_kw).pack(pady=(0, 16))

    # ── 賠率表視窗 ────────────────────────────────────
    def _show_paytable(self):
        win = tk.Toplevel(self.root)
        win.title('賠率表')
        win.configure(bg=BG)
        win.resizable(False, False)

        tk.Label(win, text='── 賠 率 表 ──', font=('Arial', 16, 'bold'),
                 fg=GOLD, bg=BG).pack(pady=(16, 8))

        for s in SYMBOLS:
            row = tk.Frame(win, bg=BG2, bd=1, relief='groove')
            row.pack(fill='x', padx=20, pady=3, ipady=4)

            sym3 = f"{s['char']} {s['char']} {s['char']}"
            tk.Label(row, text=sym3, font=('Arial', 20, 'bold'),
                     fg=s['fg'], bg=BG2, width=8).pack(side='left', padx=8)

            pay3 = 'JACKPOT' if s['pay3'] == 0 else f"× {s['pay3']}"
            tk.Label(row, text=pay3, font=('Arial', 13, 'bold'),
                     fg=GOLD, bg=BG2, width=9, anchor='w').pack(side='left')

            if s['pay2']:
                tk.Label(row, text=f"兩個 × {s['pay2']}",
                         font=('Arial', 11), fg='#99ccff', bg=BG2).pack(side='left', padx=8)

        note = '每次下注 5% 自動累入 JACKPOT 獎池\n空白鍵 / Enter = 快速 SPIN'
        tk.Label(win, text=note, font=('Arial', 10), fg=SILVER, bg=BG,
                 justify='center').pack(pady=10)

        tk.Button(win, text='關閉', command=win.destroy,
                  font=('Arial', 12, 'bold'), bg='#333366', fg='white',
                  relief='raised', bd=2, cursor='hand2', pady=4, padx=20
                  ).pack(pady=(0, 14))


def main():
    root = tk.Tk()
    root.geometry('430x560')
    SlotMachineApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
