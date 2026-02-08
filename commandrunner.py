import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import subprocess
import threading
import queue

class PowerShellGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PowerShell Command Runner")
        self.root.geometry("700x600")
        self.root.configure(bg='#1e1e1e')
        
        # Modern color scheme
        self.colors = {
            'bg_primary': '#1e1e1e',
            'bg_secondary': '#2d2d2d',
            'bg_tertiary': '#3c3c3c',
            'accent': '#007acc',
            'accent_hover': '#005a9e',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'success': '#4caf50',
            'error': '#f44336',
            'warning': '#ff9800'
        }
        
        # Queue for thread communication
        self.output_queue = queue.Queue()
        self.running_process = None
        
        # Track collapsible sections state
        self.quick_commands_visible = True
        
        self.setup_modern_style()
        self.setup_ui()
        self.check_output_queue()
    
    def setup_modern_style(self):
        """Configure modern styling for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure modern button styles
        style.configure('Modern.TButton',
                       background=self.colors['accent'],
                       foreground=self.colors['text_primary'],
                       borderwidth=0,
                       focuscolor='none',
                       padding=(15, 8))
        
        style.map('Modern.TButton',
                 background=[('active', self.colors['accent_hover']),
                           ('pressed', self.colors['accent_hover'])])
        
        # Configure command button styles
        style.configure('Command.TButton',
                       background=self.colors['bg_tertiary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       relief='flat',
                       focuscolor='none',
                       padding=(12, 6))
        
        style.map('Command.TButton',
                 background=[('active', self.colors['accent']),
                           ('pressed', self.colors['accent_hover'])],
                 foreground=[('active', self.colors['text_primary'])])
        
        # Configure entry style
        style.configure('Modern.TEntry',
                       fieldbackground=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       borderwidth=1,
                       insertcolor=self.colors['text_primary'])
        
        # Configure label styles
        style.configure('Title.TLabel',
                       background=self.colors['bg_primary'],
                       foreground=self.colors['text_primary'],
                       font=('Segoe UI', 18, 'bold'))
        
        style.configure('Modern.TLabel',
                       background=self.colors['bg_primary'],
                       foreground=self.colors['text_secondary'],
                       font=('Segoe UI', 10))
        
        # Configure frame styles
        style.configure('Modern.TFrame',
                       background=self.colors['bg_primary'])
        
        style.configure('Card.TFrame',
                       background=self.colors['bg_secondary'],
                       relief='flat',
                       borderwidth=1)
        
        style.configure('Modern.TLabelframe',
                       background=self.colors['bg_primary'],
                       foreground=self.colors['text_secondary'],
                       borderwidth=1,
                       relief='flat')
        
        style.configure('Modern.TLabelframe.Label',
                       background=self.colors['bg_primary'],
                       foreground=self.colors['accent'],
                       font=('Segoe UI', 11, 'bold'))
    
    def setup_ui(self):
        # Create scrollable canvas
        canvas = tk.Canvas(self.root, bg=self.colors['bg_primary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas, style='Modern.TFrame')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Main content frame with padding
        main_frame = ttk.Frame(self.scrollable_frame, padding="20", style='Modern.TFrame')
        main_frame.pack(fill="both", expand=True)
        
        # Configure grid weights for main_frame
        main_frame.columnconfigure(1, weight=1)
        
        # Header section with modern title
        header_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        header_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 25))
        
        title_label = ttk.Label(header_frame, text="PowerShell Command Runner", 
                               style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = ttk.Label(header_frame, text="Execute PowerShell commands with ease", 
                                  style='Modern.TLabel')
        subtitle_label.pack(side=tk.LEFT, padx=(15, 0))
        
        # Command input section with modern card design
        input_card = ttk.Frame(main_frame, style='Card.TFrame', padding="15")
        input_card.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        input_card.columnconfigure(1, weight=1)
        
        cmd_label = ttk.Label(input_card, text="Command:", style='Modern.TLabel')
        cmd_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 8))
        
        self.command_entry = ttk.Entry(input_card, font=('Consolas', 11), style='Modern.TEntry')
        self.command_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        self.command_entry.bind('<Return>', lambda e: self.run_command())
        
        # Control buttons with modern styling
        button_frame = ttk.Frame(input_card, style='Modern.TFrame')
        button_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        self.run_button = ttk.Button(button_frame, text="Run Command", 
                                   command=self.run_command, style='Modern.TButton')
        self.run_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_output_button = ttk.Button(button_frame, text="Clear Output", 
                                     command=self.clear_output, style='Command.TButton')
        self.clear_output_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_command_button = ttk.Button(button_frame, text="Clear Command", 
                                     command=self.clear_command, style='Command.TButton')
        self.clear_command_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="Stop", 
                                    command=self.stop_command, state='disabled', style='Command.TButton')
        self.stop_button.pack(side=tk.LEFT)
        
        # Quick Commands section with collapsible functionality
        self.setup_quick_commands_section(main_frame)
        
        # Output section with modern styling
        output_label = ttk.Label(main_frame, text="Output:", style='Modern.TLabel')
        output_label.grid(row=4, column=0, sticky=(tk.W, tk.N), pady=(15, 8))
        
        # Output text area with modern terminal styling
        output_frame = ttk.Frame(main_frame, style='Card.TFrame', padding="2")
        output_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 0))
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, 
                                                   font=('Cascadia Code', 10),
                                                   wrap=tk.WORD,
                                                   state='disabled',
                                                   bg='#0c0c0c',
                                                   fg='#ffffff',
                                                   insertbackground='#ffffff',
                                                   selectbackground='#264f78',
                                                   borderwidth=0,
                                                   highlightthickness=0,
                                                   height=15)
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Modern status bar
        status_frame = ttk.Frame(main_frame, style='Card.TFrame', padding="8")
        status_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(15, 0))
        
        status_icon = ttk.Label(status_frame, text="Status:", style='Modern.TLabel')
        status_icon.pack(side=tk.LEFT, padx=(0, 8))
        
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(status_frame, textvariable=self.status_var, 
                             style='Modern.TLabel')
        status_bar.pack(side=tk.LEFT)
    
    def insert_command(self, command):
        """Insert a common command into the entry field"""
        self.command_entry.delete(0, tk.END)
        self.command_entry.insert(0, command)
        self.command_entry.focus()
    
    def run_direct_command(self, command):
        """Run a command directly when button is pressed"""
        # Insert the command into the entry field so user can see what's running
        self.command_entry.delete(0, tk.END)
        self.command_entry.insert(0, command)
        
        # Run the command immediately
        self.run_command()
    
    def run_command(self):
        """Run the PowerShell command in a separate thread"""
        command = self.command_entry.get().strip()
        if not command:
            messagebox.showwarning("Warning", "Please enter a command to run.")
            return
        
        # Disable run button and enable stop button
        self.run_button.config(state='disabled')
        self.stop_button.config(state='normal')
        self.status_var.set(f"Running: {command}")
        
        # Clear previous output
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state='disabled')
        
        # Start command in separate thread
        thread = threading.Thread(target=self.execute_command, args=(command,))
        thread.daemon = True
        thread.start()
    
    def execute_command(self, command):
        """Execute PowerShell command and capture output"""
        try:
            # Create PowerShell process
            self.running_process = subprocess.Popen(
                ['powershell', '-Command', command],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            # Read output and error streams
            stdout, stderr = self.running_process.communicate()
            
            if stdout:
                for line in stdout.strip().split('\n'):
                    if line:
                        self.output_queue.put(('stdout', line))
            
            if stderr:
                for line in stderr.strip().split('\n'):
                    if line:
                        self.output_queue.put(('stderr', line))
            
            # Command finished
            return_code = self.running_process.returncode
            if return_code == 0:
                self.output_queue.put(('status', f"Command completed successfully (Exit code: {return_code})"))
            else:
                self.output_queue.put(('status', f"Command failed with exit code: {return_code}"))
                
        except Exception as e:
            self.output_queue.put(('error', f"Error executing command: {str(e)}"))
        finally:
            self.output_queue.put(('finished', None))
            self.running_process = None
    
    def check_output_queue(self):
        """Check for output from the command thread"""
        try:
            while True:
                msg_type, content = self.output_queue.get_nowait()
                
                if msg_type == 'finished':
                    # Re-enable run button and disable stop button
                    self.run_button.config(state='normal')
                    self.stop_button.config(state='disabled')
                    self.status_var.set("Ready")
                    break
                
                # Add content to output text
                self.output_text.config(state='normal')
                
                if msg_type == 'stdout':
                    self.output_text.insert(tk.END, content + '\n')
                elif msg_type == 'stderr':
                    self.output_text.insert(tk.END, f"ERROR: {content}\n", 'error')
                elif msg_type == 'status':
                    self.output_text.insert(tk.END, f"\n--- {content} ---\n", 'status')
                elif msg_type == 'error':
                    self.output_text.insert(tk.END, f"SYSTEM ERROR: {content}\n", 'error')
                
                # Configure text tags for modern colored output
                self.output_text.tag_config('error', foreground='#ff6b6b', font=('Cascadia Code', 10, 'bold'))
                self.output_text.tag_config('status', foreground='#4ecdc4', font=('Cascadia Code', 10, 'bold'))
                self.output_text.tag_config('success', foreground='#4caf50', font=('Cascadia Code', 10, 'bold'))
                
                self.output_text.config(state='disabled')
                self.output_text.see(tk.END)
                
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_output_queue)
    
    def stop_command(self):
        """Stop the currently running command"""
        if self.running_process:
            try:
                # Terminate the process
                self.running_process.terminate()
                self.output_queue.put(('status', "Command stopped by user"))
            except Exception as e:
                self.output_queue.put(('error', f"Error stopping command: {str(e)}"))
            finally:
                self.output_queue.put(('finished', None))

    def clear_output(self):
        """Clear the output text area"""
        self.output_text.config(state='normal')
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state='disabled')
        self.status_var.set("Output cleared")
    
    def clear_command(self):
        """Clear the command input field"""
        self.command_entry.delete(0, tk.END)
        self.command_entry.focus()
        self.status_var.set("Command cleared")
    
    def setup_quick_commands_section(self, parent):
        """Setup the collapsible Quick Commands section"""
        # Header frame with toggle button
        quick_header_frame = ttk.Frame(parent, style='Modern.TFrame')
        quick_header_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.quick_toggle_btn = ttk.Button(quick_header_frame, text="Quick Commands", 
                                         command=self.toggle_quick_commands, style='Command.TButton')
        self.quick_toggle_btn.pack(side=tk.LEFT)
        
        # Commands frame
        self.quick_commands_frame = ttk.Frame(parent, style='Card.TFrame', padding="15")
        self.quick_commands_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        quick_commands = [
            ("List Files", "Get-ChildItem"),
            ("Current Dir", "Get-Location"),
            ("System Info", "Get-ComputerInfo"),
            ("Processes", "Get-Process"),
            ("Network", "Get-NetAdapter"),
            ("Disk Space", "Get-WmiObject -Class Win32_LogicalDisk")
        ]
        
        for i, (name, cmd) in enumerate(quick_commands):
            btn = ttk.Button(self.quick_commands_frame, text=name, width=15,
                           command=lambda c=cmd: self.run_direct_command(c),
                           style='Command.TButton')
            btn.grid(row=i//3, column=i%3, padx=8, pady=6, sticky=(tk.W, tk.E))
        
        # Configure column weights for even distribution
        for i in range(3):
            self.quick_commands_frame.columnconfigure(i, weight=1)

    def toggle_quick_commands(self):
        """Toggle visibility of Quick Commands section"""
        if self.quick_commands_visible:
            self.quick_commands_frame.grid_remove()
            self.quick_toggle_btn.config(text="Quick Commands")
            self.quick_commands_visible = False
        else:
            self.quick_commands_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
            self.quick_toggle_btn.config(text="Quick Commands")
            self.quick_commands_visible = True

if __name__ == "__main__":
    root = tk.Tk()
    app = PowerShellGUI(root)
    root.mainloop()
