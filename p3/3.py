
import random
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk
from tkinter import font as tkFont
import math

# -------------------------
# File Object
class File:
    def __init__(self, name):
        self.name = name
        self.infected = False
        self.quarantined = False
        self.quarantine_timer = 0

# -------------------------
# Computer Object
class Computer:
    def __init__(self, name, file_count=6):
        self.name = name
        self.files = [File(f"{name}_file_{i}.txt") for i in range(file_count)]
        self.infected = False

    def infect_file(self, chance=0.3):
        target = random.choice(self.files)
        if not target.infected and not target.quarantined and random.random() < chance:
            target.infected = True
            self.infected = True
            return target.name
        return None

    def spread_within(self, chance=0.2):
        events = []
        for file in self.files:
            if file.infected and not file.quarantined:
                target = random.choice(self.files)
                if not target.infected and random.random() < chance:
                    target.infected = True
                    self.infected = True
                    events.append(f"{target.name} infected internally")
        return events

    def scan_and_quarantine(self, chance=0.3):
        events = []
        for file in self.files:
            if file.infected and not file.quarantined and random.random() < chance:
                file.quarantined = True
                file.quarantine_timer = 2
                events.append(f"{file.name} quarantined")
        return events

    def recover_files(self):
        events = []
        for file in self.files:
            if file.quarantined:
                file.quarantine_timer -= 1
                if file.quarantine_timer <= 0:
                    file.infected = False
                    file.quarantined = False
                    events.append(f"{file.name} recovered")
        self.infected = any(f.infected for f in self.files)
        return events

# -------------------------
# Virus Simulation
class VirusSimulation:
    def __init__(self, gui, computers=6, files=6, infection_chance=0.4, detection_chance=0.3):
        self.gui = gui
        self.computers = [Computer(f"PC_{i+1}", files) for i in range(computers)]
        self.infection_chance = infection_chance
        self.detection_chance = detection_chance

    def infect_random_computer(self, initial_infections=1):
        events = []
        for _ in range(initial_infections):
            comp_idx = random.randrange(len(self.computers))
            name = self.computers[comp_idx].infect_file(chance=1.0)
            events.append(f"{self.computers[comp_idx].name} initial infection → {name}")
        return events

    def step_cycle(self):
        events = []
        for comp in self.computers:
            events += comp.spread_within()
        for i, comp in enumerate(self.computers):
            if comp.infected:
                target = random.choice([c for c in self.computers if c != comp])
                fname = target.infect_file(self.infection_chance)
                if fname:
                    events.append(f"{target.name}: {fname} infected from {comp.name}")
        for comp in self.computers:
            events += comp.scan_and_quarantine(self.detection_chance)
        for comp in self.computers:
            events += comp.recover_files()
        return events

    def get_totals(self):
        total_files = sum(len(c.files) for c in self.computers)
        infected = sum(f.infected for c in self.computers for f in c.files)
        quarantined = sum(f.quarantined for c in self.computers for f in c.files)
        clean = total_files - infected - quarantined
        return total_files, infected, quarantined, clean

# -------------------------
# Modern GUI Class
class ModernVirusSimulationGUI:

    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.setup_styles()
        self.create_widgets()
        self.cycle_stats = []

        # Simulation state
        self.simulation = None
        self.current_cycle = 0
        self.total_cycles = 0
        self.running = False
        self.delay_ms = 800

    def setup_window(self):
        self.root.title("🦠 Advanced Virus Simulation Dashboard")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1a1d29")
        self.root.minsize(1200, 700)

        # Center the window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1400 // 2)
        y = (self.root.winfo_screenheight() // 2) - (900 // 2)
        self.root.geometry(f"1400x900+{x}+{y}")

    def setup_styles(self):
        # Custom fonts
        self.title_font = tkFont.Font(family="Segoe UI", size=16, weight="bold")
        self.heading_font = tkFont.Font(family="Segoe UI", size=12, weight="bold")
        self.body_font = tkFont.Font(family="Segoe UI", size=10)
        self.mono_font = tkFont.Font(family="Consolas", size=9)

        # Color scheme
        self.colors = {
            'bg_primary': '#1a1d29',
            'bg_secondary': '#242938',
            'bg_tertiary': '#2d3348',
            'accent_primary': '#3b82f6',
            'accent_success': '#10b981',
            'accent_danger': '#ef4444',
            'accent_warning': '#f59e0b',
            'text_primary': '#f8fafc',
            'text_secondary': '#cbd5e1',
            'text_muted': '#64748b',
            'border': '#374151'
        }

    def create_widgets(self):
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True, padx=10, pady=10)

        # Header
        self.create_header(main_container)

        # Content area
        content_frame = tk.Frame(main_container, bg=self.colors['bg_primary'])
        content_frame.pack(fill='both', expand=True, pady=(10, 0))

        # Left panel (controls + stats)
        left_panel = tk.Frame(content_frame, bg=self.colors['bg_secondary'], width=320)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        left_panel.pack_propagate(False)

        self.create_control_panel(left_panel)
        self.create_stats_panel(left_panel)

        # Right panel (simulation + logs)
        right_panel = tk.Frame(content_frame, bg=self.colors['bg_primary'])
        right_panel.pack(side='right', fill='both', expand=True)

        # Simulation area
        sim_frame = tk.Frame(right_panel, bg=self.colors['bg_secondary'], height=500)
        sim_frame.pack(fill='both', expand=True, pady=(0, 10))

        self.create_simulation_area(sim_frame)

        # Log area
        log_frame = tk.Frame(right_panel, bg=self.colors['bg_secondary'], height=200)
        log_frame.pack(fill='x', pady=(0, 0))
        log_frame.pack_propagate(False)

        self.create_log_area(log_frame)

    def create_header(self, parent):
        header = tk.Frame(parent, bg=self.colors['bg_secondary'], height=80)
        header.pack(fill='x', pady=(0, 10))
        header.pack_propagate(False)

        # Title and subtitle
        title_frame = tk.Frame(header, bg=self.colors['bg_secondary'])
        title_frame.pack(expand=True, fill='both')

        tk.Label(title_frame, text="🦠 Virus Simulation Dashboard", 
                font=self.title_font, bg=self.colors['bg_secondary'], 
                fg=self.colors['text_primary']).pack(pady=(15, 5))

        tk.Label(title_frame, text="Real-time network security simulation with advanced visualization", 
                font=self.body_font, bg=self.colors['bg_secondary'], 
                fg=self.colors['text_secondary']).pack()

    def create_control_panel(self, parent):
        # Control panel header
        control_header = tk.Frame(parent, bg=self.colors['bg_tertiary'], height=40)
        control_header.pack(fill='x', padx=10, pady=10)
        control_header.pack_propagate(False)

        tk.Label(control_header, text="⚙️ Simulation Controls", 
                font=self.heading_font, bg=self.colors['bg_tertiary'], 
                fg=self.colors['text_primary']).pack(pady=10)

        # Parameters frame
        params_frame = tk.Frame(parent, bg=self.colors['bg_secondary'])
        params_frame.pack(fill='x', padx=10, pady=(0, 10))

        # Input fields
        self.entry_computers = self._create_input_field(params_frame, "🖥️ Computers", "6")
        self.entry_files = self._create_input_field(params_frame, "📁 Files per Computer", "6")
        self.entry_infect = self._create_input_field(params_frame, "🦠 Infection Rate", "0.4")
        self.entry_detect = self._create_input_field(params_frame, "🛡️ Detection Rate", "0.3")
        self.entry_cycles = self._create_input_field(params_frame, "🔄 Simulation Cycles", "12")
        self.entry_delay = self._create_input_field(params_frame, "⏱️ Delay (ms)", "800")

        # Control buttons
        self.create_control_buttons(parent)

    def _create_input_field(self, parent, label, default_value):
        field_frame = tk.Frame(parent, bg=self.colors['bg_secondary'])
        field_frame.pack(fill='x', pady=5)

        tk.Label(field_frame, text=label, font=self.body_font, 
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(anchor='w')

        entry = tk.Entry(field_frame, font=self.body_font, bg=self.colors['bg_tertiary'], 
                        fg=self.colors['text_primary'], relief='flat', bd=5)
        entry.pack(fill='x', pady=(2, 0))
        entry.insert(0, default_value)
        return entry

    def create_control_buttons(self, parent):
        button_frame = tk.Frame(parent, bg=self.colors['bg_secondary'])
        button_frame.pack(fill='x', padx=10, pady=10)

        self.btn_start = tk.Button(button_frame, text="▶️ Start Simulation", 
                                  command=self.start_simulation,
                                  bg=self.colors['accent_success'], fg='white',
                                  font=self.body_font, relief='flat', bd=0,
                                  padx=20, pady=8)
        self.btn_start.pack(fill='x', pady=2)

        self.btn_stop = tk.Button(button_frame, text="⏹️ Stop Simulation", 
                                 command=self.stop_simulation,
                                 bg=self.colors['accent_danger'], fg='white',
                                 font=self.body_font, relief='flat', bd=0,
                                 padx=20, pady=8, state='disabled')
        self.btn_stop.pack(fill='x', pady=2)

        self.btn_reset = tk.Button(button_frame, text="🗑️ Clear Log", 
                                  command=self.reset_log,
                                  bg=self.colors['bg_tertiary'], fg=self.colors['text_primary'],
                                  font=self.body_font, relief='flat', bd=0,
                                  padx=20, pady=8)
        self.btn_reset.pack(fill='x', pady=2)

    def create_stats_panel(self, parent):
        stats_header = tk.Frame(parent, bg=self.colors['bg_tertiary'], height=40)
        stats_header.pack(fill='x', padx=10, pady=(10, 0))
        stats_header.pack_propagate(False)

        tk.Label(stats_header, text="📊 System Statistics", 
                font=self.heading_font, bg=self.colors['bg_tertiary'], 
                fg=self.colors['text_primary']).pack(pady=10)

        self.stats_frame = tk.Frame(parent, bg=self.colors['bg_secondary'])
        self.stats_frame.pack(fill='x', padx=10, pady=(0, 10))

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.stats_frame, variable=self.progress_var, 
                                           maximum=100, style="TProgressbar")
        self.progress_bar.pack(fill='x', pady=10)

        # Stats labels
        self.stats_labels = {}
        stats_items = [
            ("cycles", "🔄 Cycles", "0/0"),
            ("files", "📁 Total Files", "0"),
            ("clean", "✅ Clean Files", "0"),
            ("infected", "🦠 Infected", "0"),
            ("quarantined", "🛡️ Quarantined", "0")
        ]

        for key, label, default in stats_items:
            frame = tk.Frame(self.stats_frame, bg=self.colors['bg_secondary'])
            frame.pack(fill='x', pady=2)

            tk.Label(frame, text=label, font=self.body_font,
                    bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(side='left')

            self.stats_labels[key] = tk.Label(frame, text=default, font=self.heading_font,
                                            bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
            self.stats_labels[key].pack(side='right')

    def create_simulation_area(self, parent):
        # Simulation header
        sim_header = tk.Frame(parent, bg=self.colors['bg_tertiary'], height=40)
        sim_header.pack(fill='x', padx=10, pady=10)
        sim_header.pack_propagate(False)

        tk.Label(sim_header, text="🖥️ Network Visualization", 
                font=self.heading_font, bg=self.colors['bg_tertiary'], 
                fg=self.colors['text_primary']).pack(pady=10)

        # Scrollable grid area
        canvas_frame = tk.Frame(parent, bg=self.colors['bg_secondary'])
        canvas_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        self.canvas = tk.Canvas(canvas_frame, bg=self.colors['bg_secondary'], 
                               highlightthickness=0)
        scrollbar_v = tk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        scrollbar_h = tk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)

        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg_secondary'])
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar_v.set, xscrollcommand=scrollbar_h.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar_v.pack(side="right", fill="y")
        scrollbar_h.pack(side="bottom", fill="x")

    def create_log_area(self, parent):
        log_header = tk.Frame(parent, bg=self.colors['bg_tertiary'], height=30)
        log_header.pack(fill='x', padx=10, pady=(10, 5))
        log_header.pack_propagate(False)

        tk.Label(log_header, text="📋 Event Log", 
                font=self.heading_font, bg=self.colors['bg_tertiary'], 
                fg=self.colors['text_primary']).pack(pady=5)

        log_content = tk.Frame(parent, bg=self.colors['bg_secondary'])
        log_content.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        self.log_box = scrolledtext.ScrolledText(
            log_content,
            height=8,
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text_primary'],
            font=self.mono_font,
            wrap=tk.WORD,
            relief='flat',
            bd=0,
            padx=10,
            pady=5
        )
        self.log_box.pack(fill='both', expand=True)

    def start_simulation(self):
        try:
            computers = int(self.entry_computers.get())
            files = int(self.entry_files.get())
            infect = float(self.entry_infect.get())
            detect = float(self.entry_detect.get())
            cycles = int(self.entry_cycles.get())
            delay = int(self.entry_delay.get())

            if not (1 <= computers <= 50):
                raise ValueError("Computers must be between 1-50")
            if not (1 <= files <= 20):
                raise ValueError("Files must be between 1-20")
            if not (0 <= infect <= 1):
                raise ValueError("Infection rate must be between 0-1")
            if not (0 <= detect <= 1):
                raise ValueError("Detection rate must be between 0-1")

        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {e}")
            return

        self.simulation = VirusSimulation(self, computers, files, infect, detect)
        inits = self.simulation.infect_random_computer(initial_infections=max(1, computers//4))

        self.log("🚀 Starting new simulation...")
        for e in inits:
            self.log(f"⚡ {e}")

        self.current_cycle = 0
        self.total_cycles = cycles
        self.delay_ms = delay
        self.running = True
        self.cycle_stats = []

        self.btn_start.config(state='disabled')
        self.btn_stop.config(state='normal')

        self.update_display()
        self.root.after(400, self.run_cycle)

    def stop_simulation(self):
        self.running = False
        self.btn_start.config(state='normal')
        self.btn_stop.config(state='disabled')
        self.log('⏹️ Simulation stopped by user')

    def reset_log(self):
        self.log_box.delete('1.0', tk.END)
        self.log("📋 Log cleared")

    def run_cycle(self):
        if not self.running:
            return

        if self.current_cycle >= self.total_cycles:
            self.running = False
            self.btn_start.config(state='normal')
            self.btn_stop.config(state='disabled')
            self.log(f'✅ Simulation completed after {self.total_cycles} cycles')

            # Summary
            self.log("\n📊 SIMULATION SUMMARY:")
            for i, (inf, quar, clean) in enumerate(self.cycle_stats, start=1):
                self.log(f"   Cycle {i:2d}: Clean={clean:2d}, Infected={inf:2d}, Quarantined={quar:2d}")
            return

        self.current_cycle += 1
        events = self.simulation.step_cycle()
        self.update_display()

        # Track stats
        total_files, infected, quarantined, clean = self.simulation.get_totals()
        self.cycle_stats.append((infected, quarantined, clean))

        self.log(f'🔄 Cycle {self.current_cycle}: {len(events)} events occurred')
        for ev in events:
            if 'infected' in ev.lower():
                self.log(f'   🦠 {ev}')
            elif 'quarantined' in ev.lower():
                self.log(f'   🛡️ {ev}')
            elif 'recovered' in ev.lower():
                self.log(f'   ✅ {ev}')

        self.root.after(self.delay_ms, self.run_cycle)

    def update_display(self):
        if not self.simulation:
            return

        total_files, infected, quarantined, clean = self.simulation.get_totals()

        # Update progress
        progress = (self.current_cycle / max(1, self.total_cycles)) * 100
        self.progress_var.set(progress)

        # Update stats
        self.stats_labels["cycles"].config(text=f"{self.current_cycle}/{self.total_cycles}")
        self.stats_labels["files"].config(text=str(total_files))
        self.stats_labels["clean"].config(text=str(clean))
        self.stats_labels["infected"].config(text=str(infected), 
                                           fg=self.colors['accent_danger'] if infected > 0 else self.colors['text_primary'])
        self.stats_labels["quarantined"].config(text=str(quarantined),
                                              fg=self.colors['accent_warning'] if quarantined > 0 else self.colors['text_primary'])

        self.update_grid()

    def update_grid(self):
        # Clear existing grid
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if not self.simulation:
            return

        # Calculate grid layout
        num_computers = len(self.simulation.computers)
        cols = min(4, max(2, int(math.ceil(math.sqrt(num_computers)))))

        for idx, comp in enumerate(self.simulation.computers):
            row, col = divmod(idx, cols)

            # Computer frame with modern styling
            comp_frame = tk.LabelFrame(
                self.scrollable_frame, 
                text=f"  {comp.name}  ",
                bg=self.colors['bg_tertiary'],
                fg=self.colors['text_primary'],
                font=self.heading_font,
                relief='flat',
                bd=2
            )
            comp_frame.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')

            # Computer status indicator
            comp_infected = any(f.infected for f in comp.files)
            status_color = self.colors['accent_danger'] if comp_infected else self.colors['accent_success']
            status_text = "🦠 INFECTED" if comp_infected else "✅ SECURE"

            status_label = tk.Label(comp_frame, text=status_text, 
                                  bg=status_color, fg='white',
                                  font=self.body_font, padx=5, pady=2)
            status_label.pack(fill='x', pady=(0, 5))

            # Files grid within computer
            files_frame = tk.Frame(comp_frame, bg=self.colors['bg_tertiary'])
            files_frame.pack(fill='both', expand=True, padx=5, pady=5)

            files_per_row = 2
            for file_idx, file in enumerate(comp.files):
                file_row, file_col = divmod(file_idx, files_per_row)

                # Determine file status and color
                if file.quarantined:
                    bg_color = self.colors['accent_warning']
                    fg_color = 'white'
                    icon = '🛡️'
                elif file.infected:
                    bg_color = self.colors['accent_danger']
                    fg_color = 'white'
                    icon = '🦠'
                else:
                    bg_color = self.colors['accent_success']
                    fg_color = 'white'
                    icon = '📄'

                file_label = tk.Label(
                    files_frame, 
                    text=f"{icon} {file.name.split('_')[-1]}", 
                    bg=bg_color, 
                    fg=fg_color,
                    font=("Segoe UI", 8),
                    padx=3, 
                    pady=2,
                    relief='flat'
                )
                file_label.grid(row=file_row, column=file_col, padx=1, pady=1, sticky='ew')

            # Configure grid weights for responsive layout
            for i in range(files_per_row):
                files_frame.grid_columnconfigure(i, weight=1)

    def log(self, message):
        self.log_box.insert(tk.END, f"{message}\n")
        self.log_box.see(tk.END)

# -------------------------
if __name__ == '__main__':
    root = tk.Tk()
    app = ModernVirusSimulationGUI(root)
    root.mainloop()
