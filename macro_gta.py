import os
import sys
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import numpy as np
import mss
import keyboard
import pydirectinput
from PIL import Image, ImageTk
import random

# Disable pydirectinput's default 100ms pause to allow fast keystrokes
pydirectinput.PAUSE = 0.0


# Configuration file name
CONFIG_FILE = "macro_config.json"

# Default configuration
DEFAULT_CONFIG = {
    "hotkey": "F9",
    "key_delay": 0.08,
    "target_box": [958, 176, 1334, 695],

    "component_boxes": [
        [486, 288, 604, 407],  # Componente 1
        [626, 287, 744, 407],  # Componente 2
        [486, 428, 604, 546],  # Componente 3
        [626, 428, 744, 545],  # Componente 4
        [486, 568, 604, 687],  # Componente 5
        [627, 568, 743, 686],  # Componente 6
        [487, 710, 604, 826],  # Componente 7
        [627, 709, 744, 826]   # Componente 8
    ]
}

def get_resource_path(relative_path):
    # Try PyInstaller temporary folder first (bundled assets)
    try:
        base_path = sys._MEIPASS
        path0 = os.path.join(base_path, relative_path)
        if os.path.exists(path0):
            return path0
    except Exception:
        pass

    # Try current working directory
    if os.path.exists(relative_path):
        return relative_path
    
    # Try script directory
    script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    path1 = os.path.join(script_dir, relative_path)
    if os.path.exists(path1):
        return path1
        
    # Try __file__ directory (if running as python script)
    try:
        file_dir = os.path.dirname(os.path.abspath(__file__))
        path2 = os.path.join(file_dir, relative_path)
        if os.path.exists(path2):
            return path2
    except:
        pass
        
    return relative_path

def preprocess_image(img_gray):
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(img_gray, (3, 3), 0)
    # Dynamic thresholding based on max brightness
    max_val = np.max(img_gray)
    if max_val == 0:
        return img_gray
    thresh_val = max(45, int(max_val * 0.35))
    _, thresh = cv2.threshold(blurred, thresh_val, 255, cv2.THRESH_BINARY)
    return thresh


class FingerprintMacroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GTA V Fingerprint Solver")
        self.root.geometry("460x280")
        self.root.resizable(False, False)
        self.root.configure(bg="#111216")
        
        # Load Icon
        try:
            icon_path = get_resource_path("icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
        
        # State variables
        self.config = DEFAULT_CONFIG.copy()
        self.is_solving = False
        self.hotkey_handler = None
        
        # UI Styling
        self.setup_styles()
        
        # Build UI
        self.create_widgets()
        
        # Register Hotkey
        self.register_hotkey()
        
        # Log startup
        self.add_log("Macro Iniciado. Pronto para uso.")
        self.add_log(f"Ativação do macro: {self.config['hotkey']}")
        self.add_log("Nota: Jogo em Modo Janela (Alt Esq + Enter) e 1920x1080.")


    def setup_styles(self):
        # Custom dark theme configuration
        self.font_title = ("Segoe UI", 12, "bold")
        self.font_header = ("Segoe UI", 10, "bold")
        self.font_body = ("Segoe UI", 9)
        self.font_log = ("Consolas", 8)
        
        # Color palette
        self.c_bg = "#111216"
        self.c_card = "#1e2029"
        self.c_accent = "#00f0ff"  # Cyan
        self.c_success = "#00ff66" # Green
        self.c_danger = "#ff3b30"  # Red
        self.c_text = "#ffffff"
        self.c_text_dim = "#a0a5b5"

    def create_widgets(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=self.c_bg, padx=15, pady=12)
        main_frame.pack(fill="both", expand=True)

        # Header: Title and Status pill
        header_frame = tk.Frame(main_frame, bg=self.c_bg)
        header_frame.pack(fill="x", pady=(0, 10))

        title_info = tk.Frame(header_frame, bg=self.c_bg)
        title_info.pack(side="left")

        title_label = tk.Label(
            title_info, text="GTA V Fingerprint Solver",
            font=self.font_title, fg=self.c_accent, bg=self.c_bg
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            title_info, text=f"Pressione {self.config['hotkey']} na tela do hack",
            font=self.font_body, fg=self.c_text_dim, bg=self.c_bg
        )
        subtitle_label.pack(anchor="w")


        # Status Pill on the right
        self.status_var = tk.StringVar(value="AGUARDANDO HOTKEY")
        self.status_label = tk.Label(
            header_frame, textvariable=self.status_var,
            font=("Segoe UI", 9, "bold"), fg=self.c_accent, bg=self.c_card,
            padx=10, pady=4, bd=0, relief="flat"
        )
        self.status_label.pack(side="right", anchor="center")

        # Console / Terminal Card
        log_card = tk.Frame(main_frame, bg=self.c_card, padx=10, pady=8, bd=1, relief="flat")
        log_card.pack(fill="both", expand=True, pady=(0, 10))

        log_frame = tk.Frame(log_card, bg="#111216")
        log_frame.pack(fill="both", expand=True)

        self.log_text = tk.Text(
            log_frame, font=self.font_log, bg="#0f1015", fg=self.c_text_dim,
            state="disabled", wrap="word", bd=0, highlightthickness=0, height=7
        )
        self.log_text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scrollbar.set)

        # Footer Frame
        footer = tk.Frame(main_frame, bg=self.c_bg)
        footer.pack(fill="x", side="bottom", pady=(5, 0))

        # Credits (Link)
        import webbrowser
        def open_link(event):
            webbrowser.open_new("https://github.com/Ckistian-dev")

        credits_label = tk.Label(
            footer, text="github.com/Ckistian-dev",
            font=("Segoe UI", 9, "underline"), fg=self.c_accent, bg=self.c_bg,
            cursor="hand2"
        )
        credits_label.pack(side="left", anchor="w")
        credits_label.bind("<Button-1>", open_link)

        # Buttons Frame on the right
        btn_frame = tk.Frame(footer, bg=self.c_bg)
        btn_frame.pack(side="right")

        # Help Button
        self.btn_help = tk.Button(
            btn_frame, text="AJUDA", font=("Segoe UI", 8, "bold"),
            bg="#2c2f3f", fg=self.c_text, activebackground="#3a3f55", activeforeground=self.c_text,
            bd=0, padx=10, pady=4, cursor="hand2", command=self.show_help
        )
        self.btn_help.pack(side="left", padx=(0, 6))

        # Solve Button
        self.btn_solve = tk.Button(
            btn_frame, text="RESOLVER (TESTE)", font=("Segoe UI", 8, "bold"),
            bg=self.c_success, fg=self.c_bg, activebackground="#00cc52", activeforeground=self.c_bg,
            bd=0, padx=10, pady=4, cursor="hand2", command=self.trigger_solve
        )
        self.btn_solve.pack(side="left")

    def show_help(self):
        help_win = tk.Toplevel(self.root)
        help_win.title("Instruções de Uso")
        help_win.geometry("400x260")
        help_win.resizable(False, False)
        help_win.configure(bg=self.c_bg)
        help_win.transient(self.root)
        help_win.grab_set()
        
        # Load Icon
        try:
            icon_path = get_resource_path("icon.ico")
            if os.path.exists(icon_path):
                help_win.iconbitmap(icon_path)
        except:
            pass
            
        # Layout
        frame = tk.Frame(help_win, bg=self.c_bg, padx=15, pady=15)
        frame.pack(fill="both", expand=True)
        
        tk.Label(
            frame, text="COMO USAR O MACRO",
            font=("Segoe UI", 11, "bold"), fg=self.c_accent, bg=self.c_bg
        ).pack(anchor="w", pady=(0, 10))
        
        instructions = (
            "1. REQUISITOS DO JOGO:\n"
            "   • Modo Janela (Alt Esquerdo + Enter ou nas configurações).\n"
            "   • Resolução recomendada: 1920x1080 (Proporção 16:9).\n\n"
            "2. ATIVAÇÃO E CUIDADOS:\n"
            "   • Fique na tela do hack de impressão digital.\n"
            "   • Pressione F9 para resolver automaticamente.\n"
            "   • NÃO clique em mais nada para não embaralhar a seleção!\n\n"
            "3. EXECUTAR COMO ADMINISTRADOR:\n"
            "   • O macro precisa ser executado como Administrador."
        )


        
        lbl_text = tk.Label(
            frame, text=instructions, font=("Segoe UI", 9),
            fg=self.c_text, bg=self.c_bg, justify="left", anchor="w"
        )
        lbl_text.pack(fill="both", expand=True, pady=(0, 15))
        
        btn_close = tk.Button(
            frame, text="ENTENDI", font=("Segoe UI", 9, "bold"),
            bg=self.c_card, fg=self.c_accent, activebackground=self.c_bg, activeforeground=self.c_accent,
            bd=1, relief="solid", highlightthickness=0, padx=15, pady=4, cursor="hand2",
            command=help_win.destroy
        )
        btn_close.pack(anchor="center")

    def register_hotkey(self):
        try:
            if self.hotkey_handler:
                keyboard.remove_hotkey(self.hotkey_handler)
            
            # Add hotkey trigger
            self.hotkey_handler = keyboard.add_hotkey(
                self.config["hotkey"],
                lambda: self.root.after(0, self.trigger_solve)
            )
            self.add_log(f"Ativação do Macro vinculada à tecla: {self.config['hotkey']}")
        except Exception as e:
            self.add_log(f"Falha ao registrar hotkey '{self.config['hotkey']}': {e}")
            messagebox.showerror("Erro de Hotkey", f"Não foi possível registrar a hotkey '{self.config['hotkey']}'.")

    def add_log(self, message):
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def set_status(self, text, color=None):
        self.status_var.set(text.upper())
        if color:
            self.status_label.config(fg=color)
        else:
            self.status_label.config(fg=self.c_accent)

    # Solve Trigger
    def trigger_solve(self):
        if self.is_solving:
            return
        
        self.is_solving = True
        self.set_status("RESOLVENDO...", self.c_success)
        
        # Run in thread so the UI does not freeze
        threading.Thread(target=self.solve_process, daemon=True).start()

    def solve_process(self):
        try:
            self.add_log("Iniciando resolução do puzzle...")
            
            # Check directories
            path_targets = get_resource_path("digitais_disponiveis")
            path_combs = get_resource_path("combinacoes_para_cada_digital")
            
            if not os.path.exists(path_targets) or not os.path.exists(path_combs):
                self.add_log("ERRO: Pastas 'digitais_disponiveis' ou 'combinacoes_para_cada_digital' não encontradas!")
                self.add_log("Por favor, garanta que as pastas de referência existem na mesma pasta do macro.")
                messagebox.showerror("Erro de Recursos", "As pastas de referência ('digitais_disponiveis' e 'combinacoes_para_cada_digital') não foram encontradas.")
                return
                
            # Capture screen
            with mss.mss() as sct:
                monitor = sct.monitors[1]
                sct_img = sct.grab(monitor)
                screenshot = np.array(sct_img)
                screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2BGR)
                
            # Crop target
            tx1, ty1, tx2, ty2 = self.config["target_box"]
            target_crop = screenshot[ty1:ty2, tx1:tx2]
            gray_target = cv2.cvtColor(target_crop, cv2.COLOR_BGR2GRAY)
            
            # Save debug target
            os.makedirs("debug", exist_ok=True)
            cv2.imwrite("debug/target.png", target_crop)
            
            # Identify target print using ORB feature matching
            orb = cv2.ORB_create(nfeatures=2000)
            bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            
            kp_tg, des_tg = orb.detectAndCompute(gray_target, None)
            
            best_target_idx = -1
            best_target_score = -1
            
            for idx in range(4):
                path = os.path.join(path_targets, f"print_{idx}.png")
                if os.path.exists(path):
                    ref_img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                    if ref_img is not None and des_tg is not None:
                        kp_ref, des_ref = orb.detectAndCompute(ref_img, None)
                        if des_ref is not None:
                            matches = bf.match(des_tg, des_ref)
                            good_matches = [m for m in matches if m.distance < 50]
                            score = len(good_matches)
                            self.add_log(f"Comparação com Digital {idx}: ORB matches = {score}")
                            if score > best_target_score:
                                best_target_score = score
                                best_target_idx = idx
                                
            # Fallback to template matching if ORB fails
            if best_target_idx == -1 or best_target_score < 15:
                self.add_log("Aviso: Poucos matches ORB. Usando Template Matching de segurança...")
                bin_target = preprocess_image(gray_target)
                best_target_idx = -1
                best_target_score_tm = -1.0
                for idx in range(4):
                    path = os.path.join(path_targets, f"print_{idx}.png")
                    if os.path.exists(path):
                        ref_img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                        if ref_img is not None:
                            ref_bin = preprocess_image(ref_img)
                            ref_resized = cv2.resize(ref_bin, (bin_target.shape[1], bin_target.shape[0]))
                            res = cv2.matchTemplate(bin_target, ref_resized, cv2.TM_CCOEFF_NORMED)
                            _, max_val, _, _ = cv2.minMaxLoc(res)
                            if max_val > best_target_score_tm:
                                best_target_score_tm = max_val
                                best_target_idx = idx
            
            if best_target_idx == -1:
                self.add_log("ERRO: Não foi possível identificar a digital alvo.")
                return
                
            self.add_log(f"Digital identificada: Digital {best_target_idx} (Confiança ORB: {best_target_score})")
            
            # Load the 4 correct components for this target print
            comp_templates = []
            for i in range(4):
                path = os.path.join(path_combs, str(best_target_idx), f"{i}.png")
                if os.path.exists(path):
                    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                    if img is not None:
                        comp_templates.append(img)
                        
            if len(comp_templates) != 4:
                self.add_log(f"ERRO: Esperava-se 4 templates em 'combinacoes_para_cada_digital/{best_target_idx}', encontrados {len(comp_templates)}.")
                return
                
            # Get allowed template locations in the target fingerprint (scale 2.4)
            template_locs = []
            for idx, t_img in enumerate(comp_templates):
                w = int(t_img.shape[1] * 2.4)
                h = int(t_img.shape[0] * 2.4)
                t_res = cv2.resize(t_img, (w, h))
                res = cv2.matchTemplate(gray_target, t_res, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                template_locs.append(max_loc)
                
            # Match the 8 screen components against the target fingerprint (scale 1.25)
            component_boxes = self.config["component_boxes"]
            component_matches = []
            
            for i in range(8):
                x1, y1, x2, y2 = component_boxes[i]
                
                # Crop with a slight margin to remove the gray border
                cell_w = x2 - x1
                cell_h = y2 - y1
                pad_x = int(cell_w * 0.10)
                pad_y = int(cell_h * 0.10)
                
                crop_x1 = x1 + pad_x
                crop_y1 = y1 + pad_y
                crop_x2 = x2 - pad_x
                crop_y2 = y2 - pad_y
                
                cell_crop = screenshot[crop_y1:crop_y2, crop_x1:crop_x2]
                gray_cell = cv2.cvtColor(cell_crop, cv2.COLOR_BGR2GRAY)
                
                # Save debug component
                cv2.imwrite(f"debug/component_{i+1}.png", cell_crop)
                
                # Match component against target fingerprint at scale 1.25
                w = int(gray_cell.shape[1] * 1.25)
                h = int(gray_cell.shape[0] * 1.25)
                comp_res = cv2.resize(gray_cell, (w, h))
                
                res = cv2.matchTemplate(gray_target, comp_res, cv2.TM_CCOEFF_NORMED)
                _, max_val, _, max_loc = cv2.minMaxLoc(res)
                
                component_matches.append((i, max_loc, max_val))
                self.add_log(f"Componente {i+1} score de similaridade: {max_val:.4f}")
                
            # Map each component to the closest template location
            associations = []
            for c_idx, c_loc, c_score in component_matches:
                best_dist = 999999
                best_t = -1
                for t_idx, t_loc in enumerate(template_locs):
                    dist = np.sqrt((c_loc[0] - t_loc[0])**2 + (c_loc[1] - t_loc[1])**2)
                    if dist < best_dist:
                        best_dist = dist
                        best_t = t_idx
                associations.append((c_idx, best_t, best_dist, c_score))
                
            # For each template, select the best candidate component (within distance threshold)
            selected_components = []
            for t_idx in range(4):
                candidates = [a for a in associations if a[1] == t_idx and a[2] < 60]
                candidates.sort(key=lambda x: x[3], reverse=True)
                if candidates:
                    selected_components.append(candidates[0][0])
                    
            selected_components = list(set(selected_components))
            
            # Fallback: if we didn't find 4 correct components, take the 4 with the highest raw scores
            if len(selected_components) < 4:
                self.add_log("Aviso: Mapeamento de localização incompleto. Usando fallback de maior score...")
                component_matches.sort(key=lambda x: x[2], reverse=True)
                selected_components = [x[0] for x in component_matches[:4]]
            else:
                self.add_log("Mapeamento de localização concluído com sucesso.")
                
            # Display best matches
            self.add_log(f"Selecionados: {[x+1 for x in selected_components]} (Scores: {[f'{component_matches[idx][2]:.2f}' for idx in selected_components]})")
            
            # Input Simulation
            delay = self.config["key_delay"]
            self.navigate_and_select(selected_components, delay)
            
            self.add_log("Concluído! Todos os botões foram pressionados.")
            
        except Exception as e:
            self.add_log(f"Erro durante a execução: {e}")
        finally:
            self.is_solving = False
            self.root.after(0, lambda: self.set_status("AGUARDANDO HOTKEY"))

    def press_key(self, key, post_delay):
        # Slower base hold time with random variance: 25ms to 55ms
        hold_time = random.uniform(0.025, 0.055)
        # Slower base delay with random variance (e.g. key_delay + 20ms to 70ms)
        actual_delay = post_delay + random.uniform(0.020, 0.070)
        
        pydirectinput.keyDown(key)
        time.sleep(hold_time)
        pydirectinput.keyUp(key)
        time.sleep(actual_delay)


    def navigate_and_select(self, targets, delay):
        # We start at (0, 0) - top-left
        current_row = 0
        current_col = 0
        
        # Sort targets to perform selection in logical visual order (minimizes moves)
        targets = sorted(targets)
        
        for idx in targets:
            target_row = idx // 2
            target_col = idx % 2
            
            # Move Row
            row_diff = target_row - current_row
            if row_diff > 0:
                for _ in range(row_diff):
                    self.press_key('down', delay)
            elif row_diff < 0:
                for _ in range(-row_diff):
                    self.press_key('up', delay)
                    
            # Move Col
            col_diff = target_col - current_col
            if col_diff > 0:
                for _ in range(col_diff):
                    self.press_key('right', delay)
            elif col_diff < 0:
                for _ in range(-col_diff):
                    self.press_key('left', delay)
            
            # Press select (Enter)
            self.press_key('enter', delay)
            
            # Update position
            current_row = target_row
            current_col = target_col
            self.add_log(f"Selecionado componente na posição {idx+1}")
            
        # Pressionar TAB após selecionar todos os 4 componentes
        self.add_log("Pressionando TAB para enviar...")
        self.press_key('tab', delay)


if __name__ == "__main__":
    # Fix DPI scaling issue on Windows to make UI sharp and screenshots scale accurately
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
        
    root = tk.Tk()
    app = FingerprintMacroApp(root)
    root.mainloop()
