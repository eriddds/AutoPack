# -code: utf-8-
# Filename: main.py
# Program_name: AutoPack
# Author: ES
# Last UpDate: 2025/10/23
# Version: 1.1.0

import os
import sys
import threading
import subprocess
import shlex
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

VERSION = "1.1.0"

class AutoPacker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"AutoPack v{VERSION} Author: ES")
        self.geometry("920x580")
        self._build_ui()

    def _build_ui(self):
        pad = 8
        frm = ttk.Frame(self, padding=pad)
        frm.pack(fill=tk.BOTH, expand=True)

        row = 0
        ttk.Label(frm, text="要打包的脚本 (.py)：").grid(column=0, row=row, sticky=tk.W, pady=(0,4))
        self.src_entry = ttk.Entry(frm, width=70)
        self.src_entry.grid(column=1, row=row, sticky=tk.W, padx=(4,0))
        ttk.Button(frm, text="选择文件", command=self.choose_script).grid(column=2, row=row, padx=6)

        row += 1
        ttk.Label(frm, text="输出目录：").grid(column=0, row=row, sticky=tk.W, pady=(10,4))
        self.out_entry = ttk.Entry(frm, width=70)
        self.out_entry.grid(column=1, row=row, sticky=tk.W, padx=(4,0))
        ttk.Button(frm, text="选择目录", command=self.choose_outdir).grid(column=2, row=row, padx=6)

        row += 1
        ttk.Label(frm, text="图标 (.ico，可选)：").grid(column=0, row=row, sticky=tk.W, pady=(10,4))
        self.icon_entry = ttk.Entry(frm, width=70)
        self.icon_entry.grid(column=1, row=row, sticky=tk.W, padx=(4,0))
        ttk.Button(frm, text="选择图标", command=self.choose_icon).grid(column=2, row=row, padx=6)

        row += 1
        ttk.Label(frm, text="hidden-import（逗号分隔，可选）：").grid(column=0, row=row, sticky=tk.W, pady=(10,4))
        self.hidden_entry = ttk.Entry(frm, width=70)
        self.hidden_entry.grid(column=1, row=row, sticky=tk.W, padx=(4,0))

        row += 1
        ttk.Label(frm, text="附加资源 (src:dest, 每行一项，可选)：").grid(column=0, row=row, sticky=tk.NW, pady=(10,4))
        self.data_text = tk.Text(frm, height=4, width=60)
        self.data_text.grid(column=1, row=row, sticky=tk.W, padx=(4,0))
        data_btn = ttk.Frame(frm)
        data_btn.grid(column=2, row=row, sticky=tk.N)
        ttk.Button(data_btn, text="添加资源文件", command=self.add_data_file).pack(fill=tk.X, pady=2)
        ttk.Button(data_btn, text="添加资源文件夹", command=self.add_data_folder).pack(fill=tk.X, pady=2)
        ttk.Button(data_btn, text="清空资源", command=lambda: self.data_text.delete("1.0", tk.END)).pack(fill=tk.X, pady=2)

        row += 1
        ttk.Label(frm, text="额外 PyInstaller 参数（直接写命令行参数）：").grid(column=0, row=row, sticky=tk.W, pady=(10,4))
        self.extra_entry = ttk.Entry(frm, width=70)
        self.extra_entry.grid(column=1, row=row, sticky=tk.W, padx=(4,0))

        row += 1
        self.onefile_var = tk.BooleanVar(value=True)
        ttk.Radiobutton(frm, text="打包为单个 EXE (--onefile)", variable=self.onefile_var, value=True).grid(column=1, row=row, sticky=tk.W)
        ttk.Radiobutton(frm, text="打包为文件夹 (--onedir)", variable=self.onefile_var, value=False).grid(column=1, row=row, sticky=tk.W, padx=200)

        row += 1
        btn_frame = ttk.Frame(frm)
        btn_frame.grid(column=1, row=row, sticky=tk.W, pady=(12,0))
        ttk.Button(btn_frame, text="检查 PyInstaller", command=self.check_pyinstaller).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="安装 PyInstaller", command=self.install_pyinstaller).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="开始打包", command=self.start_pack).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="打开输出目录", command=self.open_outdir).pack(side=tk.LEFT, padx=4)

        row += 1
        ttk.Label(frm, text="构建日志：").grid(column=0, row=row, sticky=tk.NW, pady=(12,4))
        self.log_text = tk.Text(frm, height=12, width=96, state=tk.DISABLED)
        self.log_text.grid(column=0, columnspan=3, row=row+1, sticky=tk.W, padx=4)
        self.grid_columnconfigure(1, weight=1)

    def append_log(self, txt):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, txt + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def choose_script(self):

        import os
        current_path = os.getcwd()
        home = os.path.expanduser(current_path)  # Windows 上会是 C:\Users\<用户名>
        p = filedialog.askopenfilename(
            initialdir=home,
            title="选择要打包的 Python 脚本",
            filetypes=[("Python 文件", "*.py"), ("所有文件", "*.*")]
        )
        if p:
            self.src_entry.delete(0, tk.END)
            self.src_entry.insert(0, p)

            src_dir = os.path.dirname(p)
            src_name = os.path.splitext(os.path.basename(p))[0]
            auto_outdir = os.path.join(src_dir, f"dist_{src_name}")
            os.makedirs(auto_outdir, exist_ok=True)

            self.out_entry.delete(0, tk.END)
            self.out_entry.insert(0, auto_outdir)

    def choose_outdir(self):
        import os
        home = os.path.expanduser("~")
        d = filedialog.askdirectory(
            initialdir=home,
            title="选择输出目录"
        )
        if d:
            self.out_entry.delete(0, tk.END)
            self.out_entry.insert(0, d)

    def choose_icon(self):
        p = filedialog.askopenfilename(title="选择图标 (.ico)", filetypes=[("ICO files", "*.ico")])
        if p:
            self.icon_entry.delete(0, tk.END)
            self.icon_entry.insert(0, p)

    def add_data_file(self):
        p = filedialog.askopenfilename(title="选择资源文件")
        if p:
            dest = filedialog.askdirectory(title="选择目标目录（例: . 或 assets）")
            if dest:
                self.data_text.insert(tk.END, f"{p}:{dest}\n")

    def add_data_folder(self):
        p = filedialog.askdirectory(title="选择资源文件夹")
        if p:
            dest = filedialog.askdirectory(title="选择目标目录（例: . 或 assets）")
            if dest:
                self.data_text.insert(tk.END, f"{p}{os.sep}:{dest}\n")

    def check_pyinstaller(self):
        try:
            out = subprocess.check_output([sys.executable, "-m", "PyInstaller", "--version"], stderr=subprocess.STDOUT, text=True)
            self.append_log(f"检测到 PyInstaller: {out.strip()}")
            messagebox.showinfo("检测结果", f"检测到 PyInstaller: {out.strip()}")
        except subprocess.CalledProcessError:
            self.append_log("未检测到 PyInstaller")
            messagebox.showwarning("检测结果", "未检测到 PyInstaller，请先安装。")

    def install_pyinstaller(self):
        if not messagebox.askyesno("确认", "将使用 pip 安装 PyInstaller，是否继续？"):
            return
        def _install():
            self.append_log("正在安装 PyInstaller...")
            try:
                cmd = [sys.executable, "-m", "pip", "install", "pyinstaller"]
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in proc.stdout:
                    self.append_log(line.rstrip())
                proc.wait()
                if proc.returncode == 0:
                    self.append_log("PyInstaller 安装完成。")
                    messagebox.showinfo("安装完成", "PyInstaller 安装完成。")
                else:
                    self.append_log("安装失败。")
                    messagebox.showerror("安装失败", "请检查网络或权限。")
            except Exception as e:
                self.append_log("安装错误：" + str(e))
        threading.Thread(target=_install, daemon=True).start()

    def build_command(self, src):
        outdir = self.out_entry.get().strip() or os.getcwd()
        icon = self.icon_entry.get().strip()
        hidden = self.hidden_entry.get().strip()
        data_lines = [s.strip() for s in self.data_text.get("1.0", tk.END).splitlines() if s.strip()]
        extra = self.extra_entry.get().strip()

        args = [sys.executable, "-m", "PyInstaller"]
        args.append("--onefile" if self.onefile_var.get() else "--onedir")
        args.extend(["--distpath", outdir])
        if icon:
            args.extend(["--icon", icon])
        if hidden:
            for h in [h.strip() for h in hidden.split(",") if h.strip()]:
                args.extend(["--hidden-import", h])
        for line in data_lines:
            if ":" in line:
                srcp, destp = line.split(":", 1)
                args.extend(["--add-data", f"{srcp}{os.pathsep}{destp}"])
        if extra:
            args.extend(shlex.split(extra))
        args.append(src)
        return args

    def start_pack(self):
        src = self.src_entry.get().strip()
        if not src or not os.path.isfile(src):
            messagebox.showerror("错误", "请先选择要打包的 Python 脚本 (.py)。")
            return

        if not self.out_entry.get().strip():
            src_dir = os.path.dirname(src)
            src_name = os.path.splitext(os.path.basename(src))[0]
            auto_outdir = os.path.join(src_dir, f"dist_{src_name}")
            os.makedirs(auto_outdir, exist_ok=True)
            self.out_entry.insert(0, auto_outdir)

        cmd = self.build_command(src)
        self.append_log("开始构建： " + " ".join(cmd))

        def _run():
            try:
                proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                        errors='replace')

                for line in proc.stdout:
                    self.append_log(line.rstrip())
                proc.wait()
                if proc.returncode == 0:
                    self.append_log("构建完成")
                    messagebox.showinfo("完成", f"构建完成！输出目录：\n{self.out_entry.get().strip()}")
                else:
                    self.append_log(f"构建失败，返回码：{proc.returncode}")
                    messagebox.showerror("失败", f"构建失败（返回码 {proc.returncode}）")
            except Exception as e:
                self.append_log("构建异常：" + str(e))
                messagebox.showerror("错误", str(e))

        threading.Thread(target=_run, daemon=True).start()

    def open_outdir(self):
        outdir = self.out_entry.get().strip() or os.getcwd()
        if not os.path.isdir(outdir):
            messagebox.showwarning("提示", "输出目录不存在。")
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(outdir)
            elif sys.platform.startswith("darwin"):
                subprocess.Popen(["open", outdir])
            else:
                subprocess.Popen(["xdg-open", outdir])
        except Exception as e:
            messagebox.showerror("打开失败", str(e))

if __name__ == "__main__":
    app = AutoPacker()
    app.mainloop()
