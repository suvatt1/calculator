import tkinter as tk
from tkinter import messagebox
import math
import re

# รองรับความคมชัดสูง (High DPI) บน Windows เพื่อไม่ให้โปรแกรมเบลอ
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

class AetherCalc:
    def __init__(self, root):
        self.root = root
        self.root.title("MtT-R")
        self.root.geometry("380x600")
        self.root.resizable(False, False)
        
        # สถานะการคำนวณ
        self.expression = ""
        self.history = []
        self.is_dark_mode = True
        self.is_history_open = False
        
        # กำหนดพาเลทสี (Color Palette)
        self.themes = {
            "dark": {
                "bg": "#121214",
                "display_bg": "#1A1A1E",
                "text_primary": "#FFFFFF",
                "text_secondary": "#8F8F9D",
                "btn_num": "#25252A",
                "btn_num_hover": "#323238",
                "btn_num_text": "#FFFFFF",
                "btn_op": "#2D2D35",
                "btn_op_hover": "#3A3A42",
                "btn_op_text": "#00E5FF",  # สีฟ้า Cyan เด่นสะดุดตา
                "btn_eq": "#FF5E62",       # สีแดงอมชมพูไล่เฉดเด่น
                "btn_eq_hover": "#FF7E82",
                "btn_eq_text": "#FFFFFF",
                "sidebar_bg": "#1A1A1E",
                "sidebar_text": "#E0E0E0"
            },
            "light": {
                "bg": "#F4F4F6",
                "display_bg": "#FFFFFF",
                "text_primary": "#1C1C1E",
                "text_secondary": "#8E8E93",
                "btn_num": "#FFFFFF",
                "btn_num_hover": "#E5E5EA",
                "btn_num_text": "#1C1C1E",
                "btn_op": "#E5E5EA",
                "btn_op_hover": "#D1D1D6",
                "btn_op_text": "#007AFF",  # สีฟ้าสไตล์ iOS/macOS
                "btn_eq": "#007AFF",
                "btn_eq_hover": "#3395FF",
                "btn_eq_text": "#FFFFFF",
                "sidebar_bg": "#FFFFFF",
                "sidebar_text": "#2C2C2E"
            }
        }
        
        self.current_theme = self.themes["dark"]
        
        # กำหนดคอนฟิกหลักของหน้าต่าง
        self.root.configure(bg=self.current_theme["bg"])
        
        # สร้าง Layout หลัก
        self.create_widgets()
        self.bind_keys()
        
    def create_widgets(self):
        # 1. แถบควบคุมด้านบนสุด (Top Menu Bar)
        self.top_bar = tk.Frame(self.root, bg=self.current_theme["bg"], height=40)
        self.top_bar.pack(fill=tk.X, padx=15, pady=5)
        self.top_bar.pack_propagate(False)
        
        self.brand_label = tk.Label(
            self.top_bar, 
            text="M t T - R", 
            font=("Helvetica Neue", 12, "bold"),
            bg=self.current_theme["bg"],
            fg=self.current_theme["text_primary"]
        )
        self.brand_label.pack(side=tk.LEFT)
        
        # ปุ่มเปิด/ปิดประวัติ (History Toggle Button)
        self.history_btn = tk.Button(
            self.top_bar,
            text="📜",
            font=("Segoe UI Symbol", 12),
            bg=self.current_theme["bg"],
            fg=self.current_theme["text_secondary"],
            activebackground=self.current_theme["bg"],
            activeforeground=self.current_theme["text_primary"],
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.toggle_history
        )
        self.history_btn.pack(side=tk.RIGHT, padx=5)
        
        # ปุ่มสลับธีม (Theme Toggle Button)
        self.theme_btn = tk.Button(
            self.top_bar,
            text="☀️",
            font=("Segoe UI Symbol", 12),
            bg=self.current_theme["bg"],
            fg=self.current_theme["text_secondary"],
            activebackground=self.current_theme["bg"],
            activeforeground=self.current_theme["text_primary"],
            bd=0,
            relief="flat",
            cursor="hand2",
            command=self.toggle_theme
        )
        self.theme_btn.pack(side=tk.RIGHT, padx=5)
        
        # 2. พื้นที่แสดงผลลัพธ์ (Display Screen Frame)
        self.display_frame = tk.Frame(
            self.root, 
            bg=self.current_theme["display_bg"], 
            height=130
        )
        self.display_frame.pack(fill=tk.X, padx=15, pady=10)
        self.display_frame.pack_propagate(False)
        
        # หน้าจอแสดงสมการ (Expression View)
        self.expr_label = tk.Label(
            self.display_frame,
            text="",
            font=("Segoe UI", 14),
            anchor="e",
            bg=self.current_theme["display_bg"],
            fg=self.current_theme["text_secondary"],
            padx=15
        )
        self.expr_label.pack(fill=tk.X, pady=(20, 5))
        
        # หน้าจอแสดงผลลัพธ์หลัก (Main Output View)
        self.result_label = tk.Label(
            self.display_frame,
            text="0",
            font=("Segoe UI Semibold", 28),
            anchor="e",
            bg=self.current_theme["display_bg"],
            fg=self.current_theme["text_primary"],
            padx=15
        )
        self.result_label.pack(fill=tk.X)
        
        # 3. แผงปุ่มกด (Keypad Frame)
        self.keypad_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        self.keypad_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))
        
        # จัดตารางปุ่มกด (5 แถว x 4 คอลัมน์)
        self.keypad_frame.rowconfigure((0, 1, 2, 3, 4), weight=1, uniform="equal")
        self.keypad_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="equal")
        
        # การจัดปุ่มในหน้าจอ
        buttons_layout = [
            ("C", 0, 0, "op"), ("( )", 0, 1, "op"), ("%", 0, 2, "op"), ("÷", 0, 3, "op"),
            ("7", 1, 0, "num"), ("8", 1, 1, "num"), ("9", 1, 2, "num"), ("×", 1, 3, "op"),
            ("4", 2, 0, "num"), ("5", 2, 1, "num"), ("6", 2, 2, "num"), ("-", 2, 3, "op"),
            ("1", 3, 0, "num"), ("2", 3, 1, "num"), ("3", 3, 2, "num"), ("+", 3, 3, "op"),
            ("+/-", 4, 0, "num"), ("0", 4, 1, "num"), (".", 4, 2, "num"), ("=", 4, 3, "eq")
        ]
        
        self.btn_objects = {}
        
        for text, row, col, b_type in buttons_layout:
            self.create_button(text, row, col, b_type)
            
        # 4. หน้าต่างประวัติข้างเคียง (History Panel) - จะแสดงออกทางขวาเมื่อกดปุ่มประวัติ
        self.history_frame = tk.Frame(
            self.root,
            bg=self.current_theme["sidebar_bg"],
            width=0  # เริ่มต้นที่ 0 เพื่อซ่อนไว้
        )
        self.history_frame.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_frame.pack_propagate(False)
        
        # หัวข้อประวัติ
        self.hist_title = tk.Label(
            self.history_frame,
            text="ประวัติการคำนวณ",
            font=("Segoe UI", 12, "bold"),
            bg=self.current_theme["sidebar_bg"],
            fg=self.current_theme["text_primary"],
            pady=10
        )
        
        # รายการประวัติ (Listbox + Scrollbar)
        self.hist_list = tk.Listbox(
            self.history_frame,
            font=("Segoe UI", 10),
            bg=self.current_theme["sidebar_bg"],
            fg=self.current_theme["sidebar_text"],
            bd=0,
            highlightthickness=0,
            selectbackground=self.current_theme["btn_num_hover"]
        )
        self.hist_scrollbar = tk.Scrollbar(self.history_frame, command=self.hist_list.yview)
        self.hist_list.configure(yscrollcommand=self.hist_scrollbar.set)
        
        # ปุ่มล้างประวัติ
        self.clear_hist_btn = tk.Button(
            self.history_frame,
            text="ล้างประวัติทั้งหมด",
            font=("Segoe UI", 10),
            bg=self.current_theme["btn_num"],
            fg=self.current_theme["btn_op_text"],
            activebackground=self.current_theme["btn_num_hover"],
            activeforeground=self.current_theme["btn_op_text"],
            bd=0,
            relief="flat",
            cursor="hand2",
            pady=8,
            command=self.clear_history
        )
        
        # ดับเบิ้ลคลิกในประวัติเพื่อดึงค่ากลับมาใช้
        self.hist_list.bind("<Double-Button-1>", self.reuse_history)
        
    def create_button(self, text, row, col, b_type):
        # โหลดสไตล์สีตามประเภทของปุ่ม
        if b_type == "num":
            bg = self.current_theme["btn_num"]
            hover_bg = self.current_theme["btn_num_hover"]
            fg = self.current_theme["btn_num_text"]
        elif b_type == "op":
            bg = self.current_theme["btn_op"]
            hover_bg = self.current_theme["btn_op_hover"]
            fg = self.current_theme["btn_op_text"]
        else:  # eq (เครื่องหมายเท่ากับ)
            bg = self.current_theme["btn_eq"]
            hover_bg = self.current_theme["btn_eq_hover"]
            fg = self.current_theme["btn_eq_text"]
            
        btn = tk.Button(
            self.keypad_frame,
            text=text,
            font=("Segoe UI", 16),
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            bd=0,
            relief="flat",
            cursor="hand2"
        )
        btn.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
        
        # ผูกฟังก์ชันคลิก
        btn.configure(command=lambda t=text: self.on_button_click(t))
        
        # ผูกเอฟเฟกต์โฮเวอร์ (Hover Effects)
        btn.bind("<Enter>", lambda e, b=btn, h=hover_bg: b.configure(bg=h))
        btn.bind("<Leave>", lambda e, b=btn, o=bg: b.configure(bg=o))
        
        # เก็บ Object ปุ่มไว้เพื่อใช้ยามสลับธีม
        self.btn_objects[text] = (btn, b_type)
        
    def on_button_click(self, char):
        # เสียง/การตอบสนองเชิงฟิสิกส์จำลอง (Micro-animations - กดแล้วขยาย/ยุบเล็กน้อย)
        if char in self.btn_objects:
            btn = self.btn_objects[char][0]
            original_font = btn.cget("font")
            # ยุบฟอนต์ลงชั่วครู่
            btn.configure(font=("Segoe UI", 14))
            self.root.after(100, lambda: btn.configure(font=original_font))

        if char == "C":
            self.expression = ""
            self.result_label.configure(text="0")
            self.expr_label.configure(text="")
        elif char == "=":
            self.evaluate_expression()
        elif char == "+/-":
            self.negate_current_number()
        elif char == "%":
            self.expression += "%"
            self.expr_label.configure(text=self.expression)
        elif char == "( )":
            self.handle_parentheses()
        else:
            # แปลงสัญลักษณ์การแสดงผลให้เป็นเครื่องหมายทางคณิตศาสตร์
            char_map = {"÷": "/", "×": "*"}
            self.expression += char_map.get(char, char)
            self.expr_label.configure(text=self.expression.replace("/", "÷").replace("*", "×"))
            
            # ประเมินผลลัพธ์แบบเรียลไทม์ (Live Preview)
            self.live_preview()
            
    def live_preview(self):
        try:
            temp_expr = self.expression
            # จัดรูปแบบเปอร์เซ็นต์
            temp_expr = re.sub(r'(\d+)%', r'(\1/100)', temp_expr)
            if temp_expr and temp_expr[-1] not in ["+", "-", "*", "/", "."]:
                preview_val = eval(temp_expr, {"__builtins__": None}, {"math": math})
                # ตัดทศนิยมกรณีหลักยาวมาก
                if isinstance(preview_val, float):
                    if preview_val.is_integer():
                        preview_val = int(preview_val)
                    else:
                        preview_val = round(preview_val, 8)
                self.result_label.configure(text=str(preview_val))
        except Exception:
            pass  # ไม่ต้องทำอะไรหากเขียนสูตรยังไม่สมบูรณ์
            
    def handle_parentheses(self):
        # นับวงเล็บเปิดและวงเล็บปิดในระบบ ณ ปัจจุบัน
        open_count = self.expression.count("(")
        close_count = self.expression.count(")")
        
        # ตัดสินใจว่าจะใส่วงเล็บเปิดหรือปิด
        if open_count == close_count or self.expression.endswith(("+", "-", "*", "/", "(")):
            self.expression += "("
        else:
            self.expression += ")"
            
        self.expr_label.configure(text=self.expression.replace("/", "÷").replace("*", "×"))
        
    def negate_current_number(self):
        # ตรวจสอบหาตัวเลขหลังสุดเพื่อแปลงค่าบวก/ลบ
        match = re.search(r'(-?\d+\.?\d*)$', self.expression)
        if match:
            num = match.group(1)
            # ตัดตัวเลขออกจากสมการก่อน
            self.expression = self.expression[:-len(num)]
            if num.startswith("-"):
                # จากลบกลายเป็นบวก
                self.expression += num[1:]
            else:
                # จากบวกกลายเป็นลบ
                self.expression += f"-{num}"
                
            self.expr_label.configure(text=self.expression.replace("/", "÷").replace("*", "×"))
            self.live_preview()
            
    def evaluate_expression(self):
        if not self.expression:
            return
            
        try:
            # จัดรูปแบบตัวแปร เช่น % ให้เป็นสูตรคำนวณทางวิทยาศาสตร์
            formatted_expr = self.expression
            formatted_expr = re.sub(r'(\d+)%', r'(\1/100)', formatted_expr)
            
            # คำนวณสมการอย่างปลอดภัย
            raw_result = eval(formatted_expr, {"__builtins__": None}, {"math": math})
            
            # ตรวจสอบประเภทและจัดรูปแบบผลลัพธ์
            if isinstance(raw_result, float):
                if raw_result.is_integer():
                    result = int(raw_result)
                else:
                    result = round(raw_result, 8)
            else:
                result = raw_result
                
            # แปลงผลลัพธ์เป็นข้อความ
            result_str = str(result)
            
            # บันทึกเข้าประวัติ
            display_expr = self.expression.replace("/", "÷").replace("*", "×")
            self.history.append(f"{display_expr} = {result_str}")
            self.update_history_widget()
            
            # อัปเดตการแสดงผล
            self.expr_label.configure(text=display_expr)
            self.result_label.configure(text=result_str)
            
            # เซ็ตค่าการคำนวณปัจจุบันให้เป็นผลลัพธ์เพื่อนำไปคำนวณต่อ
            self.expression = result_str
            
        except ZeroDivisionError:
            self.result_label.configure(text="หารด้วย 0 ไม่ได้")
            self.expression = ""
        except Exception:
            self.result_label.configure(text="สมการไม่ถูกต้อง")
            self.expression = ""
            
    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.current_theme = self.themes["dark"] if self.is_dark_mode else self.themes["light"]
        
        # เปลี่ยนสัญลักษณ์ของปุ่มสลับธีม
        self.theme_btn.configure(text="☀️" if self.is_dark_mode else "🌙")
        
        # อัปเดตสีพื้นหลังและสีอักษรของเฟรมหลัก
        self.root.configure(bg=self.current_theme["bg"])
        self.top_bar.configure(bg=self.current_theme["bg"])
        self.brand_label.configure(
            bg=self.current_theme["bg"], 
            fg=self.current_theme["text_primary"]
        )
        self.theme_btn.configure(
            bg=self.current_theme["bg"], 
            fg=self.current_theme["text_secondary"],
            activebackground=self.current_theme["bg"],
            activeforeground=self.current_theme["text_primary"]
        )
        self.history_btn.configure(
            bg=self.current_theme["bg"], 
            fg=self.current_theme["text_secondary"],
            activebackground=self.current_theme["bg"],
            activeforeground=self.current_theme["text_primary"]
        )
        
        # อัปเดตสีหน้าจอแสดงผล
        self.display_frame.configure(bg=self.current_theme["display_bg"])
        self.expr_label.configure(
            bg=self.current_theme["display_bg"], 
            fg=self.current_theme["text_secondary"]
        )
        self.result_label.configure(
            bg=self.current_theme["display_bg"], 
            fg=self.current_theme["text_primary"]
        )
        self.keypad_frame.configure(bg=self.current_theme["bg"])
        
        # อัปเดตสีปุ่มกดทีละปุ่ม
        for text, (btn, b_type) in self.btn_objects.items():
            if b_type == "num":
                bg = self.current_theme["btn_num"]
                hover_bg = self.current_theme["btn_num_hover"]
                fg = self.current_theme["btn_num_text"]
            elif b_type == "op":
                bg = self.current_theme["btn_op"]
                hover_bg = self.current_theme["btn_op_hover"]
                fg = self.current_theme["btn_op_text"]
            else:
                bg = self.current_theme["btn_eq"]
                hover_bg = self.current_theme["btn_eq_hover"]
                fg = self.current_theme["btn_eq_text"]
                
            btn.configure(
                bg=bg, 
                fg=fg, 
                activebackground=hover_bg, 
                activeforeground=fg
            )
            # ล้าง Bind เดิมและสวม Bind ใหม่สำหรับเอฟเฟกต์โฮเวอร์
            btn.bind("<Enter>", lambda e, b=btn, h=hover_bg: b.configure(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, o=bg: b.configure(bg=o))
            
        # อัปเดตสีในส่วนของประวัติการทำงาน (History Sidebar)
        self.history_frame.configure(bg=self.current_theme["sidebar_bg"])
        self.hist_title.configure(
            bg=self.current_theme["sidebar_bg"], 
            fg=self.current_theme["text_primary"]
        )
        self.hist_list.configure(
            bg=self.current_theme["sidebar_bg"], 
            fg=self.current_theme["sidebar_text"],
            selectbackground=self.current_theme["btn_num_hover"]
        )
        self.clear_hist_btn.configure(
            bg=self.current_theme["btn_num"],
            fg=self.current_theme["btn_op_text"],
            activebackground=self.current_theme["btn_num_hover"],
            activeforeground=self.current_theme["btn_op_text"]
        )
        
    def toggle_history(self):
        self.is_history_open = not self.is_history_open
        if self.is_history_open:
            # ขยายขนาดหน้าต่างเพื่อแสดงประวัติการคำนวณด้านข้าง
            self.root.geometry("660x600")
            self.history_frame.pack(side=tk.RIGHT, fill=tk.Y)
            self.history_frame.configure(width=280)
            
            # โหลดข้อมูลภายในเฟรมข้างเคียง
            self.hist_title.pack(side=tk.TOP, fill=tk.X)
            self.hist_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            self.hist_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
            self.clear_hist_btn.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        else:
            # ซ่อนส่วนของประวัติการคำนวณและลดขนาดหน้าต่างลงเท่าเดิม
            self.hist_title.pack_forget()
            self.hist_scrollbar.pack_forget()
            self.hist_list.pack_forget()
            self.clear_hist_btn.pack_forget()
            self.history_frame.configure(width=0)
            self.history_frame.pack_forget()
            self.root.geometry("380x600")
            
    def update_history_widget(self):
        self.hist_list.delete(0, tk.END)
        for item in reversed(self.history):
            self.hist_list.insert(tk.END, item)
            
    def clear_history(self):
        if messagebox.askyesno("ลบประวัติ", "คุณแน่ใจว่าต้องการล้างประวัติการคำนวณทั้งหมดหรือไม่?"):
            self.history.clear()
            self.update_history_widget()
            
    def reuse_history(self, event):
        # ดับเบิ้ลคลิกรายการในประวัติเพื่อนำผลลัพธ์กลับมาคำนวณใหม่
        selected_index = self.hist_list.curselection()
        if selected_index:
            item = self.hist_list.get(selected_index[0])
            # ดึงเฉพาะส่วนผลลัพธ์ (หลังเครื่องหมาย =)
            result_part = item.split("=")[-1].strip()
            self.expression = result_part
            self.expr_label.configure(text="")
            self.result_label.configure(text=result_part)
            
    def bind_keys(self):
        # ผูกปุ่มจากคีย์บอร์ดจริง (Keyboard Binding)
        for i in range(10):
            self.root.bind(str(i), lambda e, val=str(i): self.on_button_click(val))
            
        self.root.bind("+", lambda e: self.on_button_click("+"))
        self.root.bind("-", lambda e: self.on_button_click("-"))
        self.root.bind("*", lambda e: self.on_button_click("×"))
        self.root.bind("/", lambda e: self.on_button_click("÷"))
        self.root.bind(".", lambda e: self.on_button_click("."))
        self.root.bind("%", lambda e: self.on_button_click("%"))
        self.root.bind("(", lambda e: self.on_button_click("( )"))
        self.root.bind(")", lambda e: self.on_button_click("( )"))
        self.root.bind("<Return>", lambda e: self.on_button_click("="))
        self.root.bind("<KP_Enter>", lambda e: self.on_button_click("="))
        
        # ปุ่มลบและเคลียร์ค่า
        self.root.bind("<BackSpace>", self.on_backspace)
        self.root.bind("<Escape>", lambda e: self.on_button_click("C"))
        
    def on_backspace(self, event):
        if self.expression:
            self.expression = self.expression[:-1]
            self.expr_label.configure(text=self.expression.replace("/", "÷").replace("*", "×"))
            if self.expression:
                self.live_preview()
            else:
                self.result_label.configure(text="0")

if __name__ == "__main__":
    root = tk.Tk()
    app = AetherCalc(root)
    root.mainloop()
