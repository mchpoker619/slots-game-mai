import random
import time
import os
import sys

# UTF-8 輸出支援
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

os.system('')  # 啟用 Windows ANSI 色彩

# ── 顏色代碼 ─────────────────────────────────────
RED     = '\033[91m'
GREEN   = '\033[92m'
YELLOW  = '\033[93m'
MAGENTA = '\033[95m'
CYAN    = '\033[96m'
WHITE   = '\033[97m'
BOLD    = '\033[1m'
DIM     = '\033[2m'
RESET   = '\033[0m'

# ── 6 種符號 [顯示字, 名稱, 出現權重, 三個賠倍, 兩個賠倍, 顏色] ──
SYMBOLS = [
    ['♥', '愛心',   30,  6,  2, RED    ],  # 最常見
    ['♣', '草花',   25, 10,  0, GREEN  ],
    ['♪', '音符',   18, 18,  0, YELLOW ],
    ['★', '明星',   12, 35,  0, MAGENTA],
    ['♦', '鑽石',    8, 70,  0, CYAN   ],  # 稀有
    ['7', '幸運7',   4,  0,  8, RED    ],  # 3個=JACKPOT / 2個=8x
]

CHAR, NAME, WEIGHT, PAY3, PAY2, COLOR = range(6)
WEIGHTS     = [s[WEIGHT] for s in SYMBOLS]
JACKPOT_SEED = 1000
JACKPOT_PCT  = 0.05  # 每次下注 5% 累入獎池

LOSE_MSGS = [
    '沒中... 再來！',
    '差一點！繼續加油！',
    '運氣在下一把！',
    '不放棄就有機會！',
    '快要中了，感覺到了！',
]

# ── 工具函式 ──────────────────────────────────────
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def roll():
    return random.choices(range(len(SYMBOLS)), weights=WEIGHTS, k=3)

def sym_str(idx):
    s = SYMBOLS[idx]
    return f'{s[COLOR]}{BOLD} {s[CHAR]} {RESET}'

def calc_win(reels, bet, jackpot):
    a, b, c = reels

    # 三個相同
    if a == b == c:
        if a == 5:  # 三個 7 → JACKPOT
            return jackpot, f'★ 大 JACKPOT！贏得 {jackpot} 硬幣！★', 'jackpot'
        pay = bet * SYMBOLS[a][PAY3]
        return pay, f'三個{SYMBOLS[a][NAME]}！x{SYMBOLS[a][PAY3]} = {pay} 硬幣！', 'bigwin'

    # 兩個相同（只計算 PAY2 > 0 的符號）
    for idx in set(reels):
        if reels.count(idx) >= 2 and SYMBOLS[idx][PAY2] > 0:
            pay = bet * SYMBOLS[idx][PAY2]
            return pay, f'兩個{SYMBOLS[idx][NAME]}！x{SYMBOLS[idx][PAY2]} = {pay} 硬幣！', 'smallwin'

    return 0, random.choice(LOSE_MSGS), 'lose'

# ── 旋轉動畫 ──────────────────────────────────────
def animate():
    chars = [s[CHAR] for s in SYMBOLS]
    colors = [RED, GREEN, YELLOW, MAGENTA, CYAN, WHITE]
    for i in range(22):
        r = [f'{random.choice(colors)}{BOLD}{random.choice(chars)}{RESET}' for _ in range(3)]
        delay = 0.03 + i * 0.012  # 逐漸減速
        sys.stdout.write(
            f'\r  {YELLOW}旋轉中...{RESET}  '
            f'[ {r[0]} ]   [ {r[1]} ]   [ {r[2]} ]   '
        )
        sys.stdout.flush()
        time.sleep(delay)
    print()

# ── JACKPOT 閃爍慶祝 ───────────────────────────────
def jackpot_show(amount):
    msg_lines = [
        '★' * 35,
        '',
        f'  {"★  MEGA  JACKPOT！！！  ★":^29}',
        f'  {"贏得 {:,} 硬幣！".format(amount):^31}',
        '',
        '★' * 35,
    ]
    for flash in range(8):
        clear()
        if flash % 2 == 0:
            print()
            for line in msg_lines:
                print(f'{RED}{BOLD}{line}{RESET}')
        time.sleep(0.35)

# ── 主畫面顯示 ─────────────────────────────────────
def show_display(reels, credits, bet, jackpot, message, msg_type, spins):
    clear()
    bar  = YELLOW + BOLD + '═' * 37 + RESET
    line = YELLOW + BOLD + '─' * 37 + RESET

    if reels:
        reel_row = '   '.join([f'[{sym_str(i)}]' for i in reels])
    else:
        q = f'{WHITE}{BOLD} ? {RESET}'
        reel_row = '   '.join([f'[{q}]'] * 3)

    msg_colors = {
        'jackpot':  RED   + BOLD,
        'bigwin':   GREEN + BOLD,
        'smallwin': CYAN,
        'lose':     DIM   + WHITE,
        'info':     YELLOW,
    }
    mc = msg_colors.get(msg_type, WHITE)

    print()
    print(bar)
    print(f'  {RED}{BOLD}♠ ♥{RESET}  {YELLOW}{BOLD}M E G A   S L O T S{RESET}  {CYAN}{BOLD}♦ ♣{RESET}')
    print(bar)
    print(f'  {YELLOW}JACKPOT 獎池：{RED}{BOLD}{jackpot:>6,}{RESET} 硬幣')
    print(line)
    print()
    print(f'  {reel_row}')
    print()
    print(line)
    print(f'  {mc}{message}{RESET}')
    print(line)
    print(
        f'  {GREEN}硬幣:{RESET} {BOLD}{credits:>5,}{RESET}   '
        f'{WHITE}下注:{RESET} {RED}{BOLD}{bet:>3}{RESET}   '
        f'{DIM}已轉 {spins} 次{RESET}'
    )
    print(bar)
    print()
    print(
        f'  {WHITE}[Enter]{RESET} 拉霸   '
        f'{WHITE}[B]{RESET} 調整下注   '
        f'{WHITE}[P]{RESET} 賠率表   '
        f'{WHITE}[Q]{RESET} 離開'
    )
    print()

# ── 賠率表 ─────────────────────────────────────────
def paytable():
    clear()
    bar = YELLOW + BOLD + '═' * 35 + RESET
    print()
    print(bar)
    print(f'  {YELLOW}{BOLD}         賠  率  表{RESET}')
    print(bar)
    print()
    for s in SYMBOLS:
        c, n, w, p3, p2, col = s
        sym = f'{col}{BOLD}{c}{RESET}'
        p3_str = "JACKPOT" if p3 == 0 else f'× {p3}'
        print(f'  {sym} {sym} {sym}  {BOLD}{n:<4}{RESET}  →  下注 {BOLD}{p3_str:<10}{RESET}', end='')
        if p2:
            print(f'  |  {sym} {sym} ?  → × {p2}', end='')
        print()
    print()
    print(f'  {RED}{BOLD}「7 7 7」= 全額 JACKPOT 獎池！{RESET}')
    print(f'  {DIM}每次下注 {int(JACKPOT_PCT * 100)}% 自動累入獎池{RESET}')
    print()
    input(f'  {WHITE}按 Enter 返回...{RESET}')

# ── 開場介紹 ───────────────────────────────────────
def intro():
    clear()
    print(f'\n{RED}{BOLD}')
    print('  ╔═══════════════════════════════════╗')
    print('  ║  ♠ ♥   M E G A   S L O T S   ♦ ♣ ║')
    print('  ╚═══════════════════════════════════╝')
    print(f'{RESET}')
    print(f'{YELLOW}  6 種符號，越稀有賠得越多！{RESET}\n')
    for s in SYMBOLS:
        c, n, w, p3, p2, col = s
        bar_len = w // 3
        rarity_bar = f'{col}{"▓" * bar_len}{DIM}{"░" * (10 - bar_len)}{RESET}'
        p3_str = "JACKPOT" if p3 == 0 else f'三個 = ×{p3}'
        print(f'  {col}{BOLD}{c}{RESET}  {n:<4}  {BOLD}{p3_str:<14}{RESET}  {rarity_bar}')
    print()
    print(f'{WHITE}  初始硬幣：1,000   起始下注：10{RESET}')
    print(f'{WHITE}  三個「7」= 累積 JACKPOT 大獎！{RESET}')
    print()
    input(f'  {YELLOW}{BOLD}按 Enter 開始遊戲！{RESET}')

# ── 主程式 ─────────────────────────────────────────
def main():
    intro()

    credits   = 1000
    jackpot   = JACKPOT_SEED
    spins     = 0
    max_win   = 0
    bet       = 10
    reels     = None
    message   = '歡迎！按 Enter 開始拉霸！'
    msg_type  = 'info'

    while True:
        show_display(reels, credits, bet, jackpot, message, msg_type, spins)

        # 硬幣耗盡
        if credits <= 0:
            print(f'{RED}{BOLD}  遊戲結束！硬幣用完了！{RESET}')
            print(f'  共轉 {spins} 次，單次最高贏 {max_win:,} 硬幣\n')
            ans = input(f'  {WHITE}[R] 重新開始  [Q] 離開：{RESET}').strip().upper()
            if ans != 'R':
                break
            credits, jackpot, spins, max_win = 1000, JACKPOT_SEED, 0, 0
            reels, message, msg_type = None, '重新開始！加油！', 'info'
            continue

        cmd = input('  選擇：').strip().upper()

        if cmd == 'Q':
            break

        elif cmd == 'P':
            paytable()

        elif cmd == 'B':
            opts = [5, 10, 25, 50, 100]
            print(f'\n  調整下注（目前：{RED}{BOLD}{bet}{RESET} 硬幣）')
            for i, v in enumerate(opts, 1):
                mark = f' {GREEN}◀ 目前{RESET}' if v == bet else ''
                print(f'  [{i}] {v} 硬幣{mark}')
            ch = input(f'  選擇 (1-{len(opts)})：').strip()
            if ch.isdigit() and 1 <= int(ch) <= len(opts):
                bet = opts[int(ch) - 1]
                message, msg_type = f'下注調整為 {bet} 硬幣！', 'info'

        elif cmd in ('', 'S'):
            if credits < bet:
                message  = f'硬幣不足！(需 {bet}，剩 {credits})'
                msg_type = 'lose'
                continue

            # 扣除下注，累計獎池
            credits -= bet
            jackpot += max(1, int(bet * JACKPOT_PCT))
            spins   += 1

            # 旋轉動畫
            clear()
            print(f'\n\n{YELLOW}{BOLD}  {"═" * 37}{RESET}')
            print(f'  {YELLOW}準備...{RESET}\n')
            animate()

            # 計算結果
            reels = roll()
            payout, message, msg_type = calc_win(reels, bet, jackpot)

            if payout > 0:
                credits += payout
                max_win  = max(max_win, payout)
                if msg_type == 'jackpot':
                    jackpot_show(payout)
                    jackpot = JACKPOT_SEED
                elif msg_type == 'bigwin':
                    time.sleep(0.8)

    # 離開畫面
    clear()
    print(f'\n{YELLOW}{BOLD}  感謝遊玩 MEGA SLOTS！{RESET}')
    print(f'  最終硬幣：  {BOLD}{credits:,}{RESET}')
    print(f'  共轉了：    {BOLD}{spins}{RESET} 次')
    print(f'  單次最高：  {BOLD}{max_win:,}{RESET} 硬幣')
    net = credits - 1000
    nc  = f'{GREEN}+{net:,}' if net >= 0 else f'{RED}{net:,}'
    print(f'  淨盈虧：    {BOLD}{nc}{RESET} 硬幣')
    print()

if __name__ == '__main__':
    main()
