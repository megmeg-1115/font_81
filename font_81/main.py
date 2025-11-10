import tkinter as tk
from tkinter import messagebox

BOLD_U = "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙"
BOLD_L = "𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳"
BOLD_D = "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗"
SCRIPT_U = "𝒜𝐵𝒞𝒟𝐸𝐹𝒢𝐻𝐼𝒥𝒦ℒℳ𝒩𝒪𝒫𝒬ℛ𝒮𝒯𝒰𝒱𝒲𝒳𝒴𝒵"
SCRIPT_L = "𝒶𝒷𝒸𝒹𝑒𝒻𝑔ℎ𝒾𝒿𝓀𝓁𝓂𝓃𝑜𝓅𝓆𝓇𝓈𝓉𝓊𝓋𝓌𝓍𝓎𝓏"
DOUBLE_U = "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ"
DOUBLE_L = "𝕒𝕓𝕔𝕕𝕖𝕗𝕘𝕙𝕚𝕛𝕜𝕝𝕞𝕟𝕠𝕡𝕢𝕣𝕤𝕥𝕦𝕧𝕨𝕩𝕪𝕫"
DOUBLE_D = "𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡"

def to_fullwidth(s):
    out = []
    for ch in s:
        code = ord(ch)
        if 0x21 <= code <= 0x7E:
            out.append(chr(code + 0xFEE0))
        else:
            out.append(ch)
    return "".join(out)

def make_table(style_name):
    table = {}
    if style_name == "太字っぽく":
        for a, b in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", BOLD_U): table[a] = b
        for a, b in zip("abcdefghijklmnopqrstuvwxyz", BOLD_L): table[a] = b
        for a, b in zip("0123456789", BOLD_D): table[a] = b
    elif style_name == "手書きっぽく":
        for a, b in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", SCRIPT_U): table[a] = b
        for a, b in zip("abcdefghijklmnopqrstuvwxyz", SCRIPT_L): table[a] = b
    elif style_name == "二重線っぽく":
        for a, b in zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", DOUBLE_U): table[a] = b
        for a, b in zip("abcdefghijklmnopqrstuvwxyz", DOUBLE_L): table[a] = b
        for a, b in zip("0123456789", DOUBLE_D): table[a] = b
    return table

STYLES = ["そのまま", "太字っぽく", "手書きっぽく", "二重線っぽく", "全角にする"]

class FancyFontApp:
    def __init__(self, root):
        self.root = root
        self.root.title("フォント変換ツール（かわいいver）")
        self.root.geometry("600x400")

        # グラデーション背景
        self.canvas = tk.Canvas(root, width=600, height=400, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.draw_gradient("#ffe6f9", "#e6f0ff")  # ピンク→ラベンダー

        # メインフレーム（半透明風）
        self.frame = tk.Frame(root, bg="#fff8fc", bd=2, relief="flat")
        self.frame.place(relx=0.5, rely=0.5, anchor="center", width=560, height=360)

        self.text_var = tk.StringVar()
        self.style_var = tk.StringVar(value=STYLES[0])

        tk.Label(self.frame, text="変換したい文字を入力", bg="#fff8fc").pack(anchor="w", padx=15, pady=(10,0))
        self.entry = tk.Entry(self.frame, textvariable=self.text_var, font=("Meiryo", 11))
        self.entry.pack(fill="x", padx=15, pady=5)
        self.entry.bind("<KeyRelease>", self.update_preview)

        tk.Label(self.frame, text="スタイルをえらぶ", bg="#fff8fc").pack(anchor="w", padx=15)
        self.style_menu = tk.OptionMenu(self.frame, self.style_var, *STYLES, command=self.update_preview_from_menu)
        self.style_menu.pack(anchor="w", padx=15, pady=3)

        preview_frame = tk.LabelFrame(self.frame, text="プレビュー", bg="#fff8fc", fg="#555")
        preview_frame.pack(padx=15, pady=10, fill="both", expand=True)

        self.preview_label = tk.Label(
            preview_frame,
            text="ここに表示されます",
            bg="white",
            fg="#444",
            anchor="nw",
            justify="left",
            font=("Meiryo", 18),
            wraplength=500,
            bd=2,
            relief="groove"
        )
        self.preview_label.pack(fill="both", expand=True, padx=10, pady=10)

        copy_btn = tk.Button(self.frame, text="この文字をコピー", command=self.copy_text, bg="#d8ccff", relief="ridge")
        copy_btn.pack(anchor="e", padx=15, pady=5)

        self.update_preview()

    def draw_gradient(self, color1, color2):
        """上から下へグラデーション"""
        for i in range(400):
            ratio = i / 400
            r1, g1, b1 = self.root.winfo_rgb(color1)
            r2, g2, b2 = self.root.winfo_rgb(color2)
            nr = int(r1 + (r2 - r1) * ratio) >> 8
            ng = int(g1 + (g2 - g1) * ratio) >> 8
            nb = int(b1 + (b2 - b1) * ratio) >> 8
            color = f"#{nr:02x}{ng:02x}{nb:02x}"
            self.canvas.create_line(0, i, 600, i, fill=color)

    def convert_text(self, text, style_name):
        if style_name == "そのまま":
            return text
        if style_name == "全角にする":
            return to_fullwidth(text)
        table = make_table(style_name)
        return "".join([table.get(ch, ch) for ch in text])

    def update_preview(self, event=None):
        text = self.text_var.get()
        style = self.style_var.get()
        converted = self.convert_text(text, style)
        self.preview_label.configure(text=converted)

    def update_preview_from_menu(self, value):
        self.update_preview()

    def copy_text(self):
        text = self.preview_label.cget("text")
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("コピー完了", "プレビューの文字をコピーしました。")

if __name__ == "__main__":
    root = tk.Tk()
    app = FancyFontApp(root)
    root.mainloop()
