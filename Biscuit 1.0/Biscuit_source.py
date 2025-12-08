import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

import itertools

class CSVGrapherApp:
    # Initialize the application
    def __init__(self, master):
        self.master = master
        master.title("Biscuit - HotTray Visualizer rev1.0")
        master.geometry("1200x800")
        master.protocol("WM_DELETE_WINDOW", self.on_close)

        # Layout
        self.main_frame = tk.Frame(master)
        self.main_frame.pack(fill="both", expand=True)

        self.plot_frame = tk.Frame(self.main_frame)
        self.plot_frame.pack(side="left", fill="both", expand=True)

        self.control_frame = tk.Frame(self.main_frame, padx=10, pady=10)
        self.control_frame.pack(side="right", fill="y")

        # Buttons
        self.load_button = tk.Button(self.control_frame, text="Load Variable CSV", command=self.load_data_csv)
        self.load_button.pack(pady=(0, 10))

        self.load_alarm_button = tk.Button(self.control_frame, text="Load Alarm CSV", command=self.load_alarm_csv)
        self.load_alarm_button.pack(pady=(0, 10))

        self.load_event_button = tk.Button(self.control_frame, text="Load Event CSV", command=self.load_event_csv)
        self.load_event_button.pack(pady=(0, 10))

        self.load_step_button = tk.Button(self.control_frame, text="Load Step CSV", command=self.load_step_csv)
        self.load_step_button.pack(pady=(0, 10))

        # Selection areas placed into tabs (Variables / Alarms / Events)
        self.notebook = ttk.Notebook(self.control_frame)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))

        # Variables tab
        self.tab_columns = tk.Frame(self.notebook)
        self.notebook.add(self.tab_columns, text="Variables")

        tk.Label(self.tab_columns, text="Select Variables to Graph:", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        # Select All button for Variables
        btn_frame = tk.Frame(self.tab_columns)
        btn_frame.pack(fill="x", pady=(0, 5))
        self.select_all_var = tk.BooleanVar(value=False)
        self.select_all_chk = tk.Checkbutton(
            btn_frame, text="Select All", variable=self.select_all_var, command=self.toggle_select_all_columns
        )
        self.select_all_chk.pack(side="left")

        self.column_listbox = tk.Listbox(
            self.tab_columns, selectmode=tk.MULTIPLE, exportselection=False
        )
        self.column_listbox.pack(fill="both", pady=(0, 10), expand=True)
        self.column_listbox.bind("<<ListboxSelect>>", self.on_selection_change)

        # Alarms tab
        self.tab_alarms = tk.Frame(self.notebook)
        self.notebook.add(self.tab_alarms, text="Alarms")

        tk.Label(self.tab_alarms, text="Select Alarms to Display:", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        # Alarms Select All checkbox
        btn_frame_alarms = tk.Frame(self.tab_alarms)
        btn_frame_alarms.pack(fill="x", pady=(0, 5))
        self.select_all_alarms_var = tk.BooleanVar(value=False)
        self.select_all_alarms_chk = tk.Checkbutton(
            btn_frame_alarms, text="Select All", variable=self.select_all_alarms_var, command=self.toggle_select_all_alarms
        )
        self.select_all_alarms_chk.pack(side="left")

        self.alarm_listbox = tk.Listbox(
            self.tab_alarms, selectmode=tk.MULTIPLE, exportselection=False
        )
        self.alarm_listbox.pack(fill="both", pady=(0, 10), expand=True)
        self.alarm_listbox.bind("<<ListboxSelect>>", self.on_selection_change)

        # Events tab
        self.tab_events = tk.Frame(self.notebook)
        self.notebook.add(self.tab_events, text="Events")

        tk.Label(self.tab_events, text="Select Events to Display:", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        # Events Select All checkbox
        btn_frame_events = tk.Frame(self.tab_events)
        btn_frame_events.pack(fill="x", pady=(0, 5))
        self.select_all_events_var = tk.BooleanVar(value=False)
        self.select_all_events_chk = tk.Checkbutton(
            btn_frame_events, text="Select All", variable=self.select_all_events_var, command=self.toggle_select_all_events
        )
        self.select_all_events_chk.pack(side="left")

        self.event_listbox = tk.Listbox(
            self.tab_events, selectmode=tk.MULTIPLE, exportselection=False
        )
        self.event_listbox.pack(fill="both", pady=(0, 10), expand=True)
        self.event_listbox.bind("<<ListboxSelect>>", self.on_selection_change)

        # Steps tab
        self.tab_steps = tk.Frame(self.notebook)
        self.notebook.add(self.tab_steps, text="Steps")

        tk.Label(self.tab_steps, text="Select Steps to Display:", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        # Steps Select All checkbox
        btn_frame_steps = tk.Frame(self.tab_steps)
        btn_frame_steps.pack(fill="x", pady=(0, 5))
        self.select_all_steps_var = tk.BooleanVar(value=False)
        self.select_all_steps_chk = tk.Checkbutton(
            btn_frame_steps, text="Select All", variable=self.select_all_steps_var, command=self.toggle_select_all_steps
        )
        self.select_all_steps_chk.pack(side="left")

        self.step_listbox = tk.Listbox(
            self.tab_steps, selectmode=tk.MULTIPLE, exportselection=False
        )
        self.step_listbox.pack(fill="both", pady=(0, 10), expand=True)
        self.step_listbox.bind("<<ListboxSelect>>", self.on_selection_change)

        # Plot
        self.fig, self.ax = plt.subplots(figsize=(7, 5))
        self.ax.set_title("Load a CSV to begin")
        self.ax.set_xlabel("Datetime")
        self.ax.set_ylabel("Value")

        # Matplotlib canvas
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Toolbar
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Cursor annotation and marker
        self.cursor_annotation = self.ax.annotate(
            "",
            xy=(0, 0),
            xytext=(10, 10),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="w"),
            fontsize=9,
            color="black",
            visible=False
        )
        self.cursor_marker, = self.ax.plot(
            [], [], 
            marker="o", 
            markersize=6, 
            color="red", 
            visible=False
        )

        # Connect mouse motion event
        self.canvas.mpl_connect("motion_notify_event", self.show_cursor_values)

        # Data
        self.df = None
        self.alarms_df = None
        self.events_df = None
        self.steps_df = None

    # Load variable CSV
    def load_data_csv(self):
        # Prompt for file
        file_path = filedialog.askopenfilename(title="Open CSV File", filetypes=[("CSV Files", "*.csv")])

        # If no file selected, return
        if not file_path:
            return
        try:
            # Load CSV
            self.df = pd.read_csv(file_path)
            if len(self.df.columns) < 3:
                messagebox.showerror("Error", "CSV must have at least 3 columns (Date, Time, Data).")
                return

            # Parse datetime
            self.df['datetime'] = pd.to_datetime(
                self.df['Date'].astype(str) + ' ' + self.df['Time'].astype(str),
                format='%y/%m/%d %H:%M:%S',
                errors='coerce'
            )
            # Drop rows with invalid datetime
            self.df.dropna(subset=['datetime'], inplace=True)

            # Get numeric columns
            numeric_cols = self.df.select_dtypes(include=['number']).columns.tolist()
            if not numeric_cols:
                messagebox.showerror("Error", "No numeric columns found to plot.")
                return

            # Populate listbox
            self.column_listbox.delete(0, tk.END)
            for col in numeric_cols:
                self.column_listbox.insert(tk.END, col)

            # Ensure Select All checkbox reflects current selection (none)
            if hasattr(self, 'select_all_var'):
                self.update_select_all_state()

            # Update plot
            self.update_plot()

            # Switch to Variables tab
            self.notebook.select(self.tab_columns)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV:\n{e}")

    # Load alarm CSV
    def load_alarm_csv(self):
        # Wrapper that prompts for a file and delegates to the generic loader
        self.load_messages_csv('alarm')
        # Switch to Alarms tab
        self.notebook.select(self.tab_alarms)

    # Load event CSV
    def load_event_csv(self):
        # Wrapper that prompts for a file and delegates to the generic loader
        self.load_messages_csv('event')
        # Switch to Events tab
        self.notebook.select(self.tab_events)

    # Load step CSV
    def load_step_csv(self):
        # Wrapper that prompts for a file and delegates to the generic loader
        self.load_messages_csv('step')
        # Switch to Steps tab
        self.notebook.select(self.tab_steps)

    # Generic loader for alarms, events, steps
    def load_messages_csv(self, kind: str):
        # Prompt for file
        file_path = filedialog.askopenfilename(title="Open CSV File", filetypes=[('CSV Files', '*.csv')])

        # If no file selected, return
        if not file_path:
            return

        try:
            # Try a few encodings to handle files containing 0xB0 or similar bytes
            read_errors = None
            for enc in ('cp1252', 'latin-1', 'utf-8'):
                try:
                    if enc == 'utf-8':
                        df = pd.read_csv(file_path, header=2, dtype=str, encoding=enc, errors='replace')
                    else:
                        df = pd.read_csv(file_path, header=2, dtype=str, encoding=enc)
                    read_errors = None
                    break
                except UnicodeDecodeError as e:
                    read_errors = e
                    df = None

            if df is None:
                raise read_errors

            # Sanitize Message(s) text, normalize common replacements into a degree sign
            if 'Message(s)' in df.columns:
                df['Message(s)'] = df['Message(s)'].astype(str)
                df['Message(s)'] = df['Message(s)'].str.replace('\ufffd', '°', regex=False)
                df['Message(s)'] = df['Message(s)'].str.replace('\u00b0', '°', regex=False)
                df['Message(s)'] = df['Message(s)'].str.replace('�', '°', regex=False)
            
            # Check required columns
            expected_cols = ['Trigger Date', 'Trigger Time']
            if not all(c in df.columns for c in expected_cols):
                messagebox.showerror('Error', f"{kind.title()} CSV format not recognized: missing 'Trigger Date' or 'Trigger Time' columns.")
                return

            # Parse datetime
            df_with_time = df[df['Trigger Time'].notna() & (df['Trigger Time'].str.strip() != '')].copy()
            if df_with_time.empty:
                messagebox.showerror('Error', f"No {kind} rows with a valid 'Trigger Time' were found in this file.")
                return
            df_with_time['datetime'] = pd.to_datetime(
                df_with_time['Trigger Date'].astype(str) + ' ' + df_with_time['Trigger Time'].astype(str),
                format='%y/%m/%d %H:%M:%S',
                errors='coerce'
            )
            df_with_time.dropna(subset=['datetime'], inplace=True)
            if df_with_time.empty:
                messagebox.showerror('Error', f'Failed to parse any valid datetimes from the {kind} CSV.')
                return

            # Attach to the right attribute
            target_attr = {
                'alarm': 'alarms_df',
                'event': 'events_df',
                'step': 'steps_df'
            }[kind]
            setattr(self, target_attr, df_with_time.reset_index(drop=True))


            # Build messages list; steps often use numbered messages so filter accordingly
            unique_msgs = sorted(df['Message(s)'].dropna().unique().tolist()) if 'Message(s)' in df.columns else []
            if kind == 'step':
                msgs = [m for m in unique_msgs if m and m.strip() and (')' in m and m.strip().split(')')[0].isdigit())]
            else:
                msgs = unique_msgs

            # Determine listbox based on kind
            listbox = {
                'alarm': self.alarm_listbox,
                'event': self.event_listbox,
                'step': self.step_listbox
            }[kind]

            # Populate listbox
            listbox.delete(0, tk.END)
            for msg in msgs:
                listbox.insert(tk.END, msg)

            # Update select-all state
            if kind == 'alarm' and hasattr(self, 'update_select_all_alarms_state'):
                self.update_select_all_alarms_state()
            if kind == 'event' and hasattr(self, 'update_select_all_events_state'):
                self.update_select_all_events_state()
            if kind == 'step' and hasattr(self, 'update_select_all_steps_state'):
                self.update_select_all_steps_state()

            self.update_plot()

        except Exception as e:
            messagebox.showerror('Error', f'Failed to load {kind.title()} CSV:\n{e}')

    # Handle selection changes in listboxes
    def on_selection_change(self, event):
        self.update_plot()
        # Keep the Select All checkboxes in sync with manual selection
        if hasattr(self, 'select_all_var'):
            self.update_select_all_state()
        if hasattr(self, 'select_all_alarms_var'):
            self.update_select_all_alarms_state()
        if hasattr(self, 'select_all_events_var'):
            self.update_select_all_events_state()
        if hasattr(self, 'select_all_steps_var'):
            self.update_select_all_steps_state()

    # Select All / Deselect All functionality
    def toggle_select_all_columns(self):
        if self.select_all_var.get():
            # select all
            if self.column_listbox.size() > 0:
                self.column_listbox.select_set(0, tk.END)
        else:
            # deselect all
            if self.column_listbox.size() > 0:
                self.column_listbox.select_clear(0, tk.END)
        self.update_plot()

    # Update Select All checkbox state
    def update_select_all_state(self):
        total = self.column_listbox.size()
        if total == 0:
            self.select_all_var.set(False)
            return
        selected = len(self.column_listbox.curselection())
        self.select_all_var.set(selected == total)

    # Alarms Select All / Deselect All functionality
    def toggle_select_all_alarms(self):
        try:
            if self.select_all_alarms_var.get():
                if self.alarm_listbox.size() > 0:
                    self.alarm_listbox.select_set(0, tk.END)
            else:
                if self.alarm_listbox.size() > 0:
                    self.alarm_listbox.select_clear(0, tk.END)
            self.update_plot()
        except Exception:
            pass

    # Update the Alarms Checkbutton state to reflect whether all alarms are selected.
    def update_select_all_alarms_state(self):
        try:
            total = self.alarm_listbox.size()
            if total == 0:
                self.select_all_alarms_var.set(False)
                return
            selected = len(self.alarm_listbox.curselection())
            self.select_all_alarms_var.set(selected == total)
        except Exception:
            pass

    # Toggle select/deselect all events based on the Checkbutton state.
    def toggle_select_all_events(self):
        try:
            if self.select_all_events_var.get():
                if self.event_listbox.size() > 0:
                    self.event_listbox.select_set(0, tk.END)
            else:
                if self.event_listbox.size() > 0:
                    self.event_listbox.select_clear(0, tk.END)
            self.update_plot()
        except Exception:
            pass

    # Update the Steps Checkbutton state to reflect whether all steps are selected.
    def update_select_all_steps_state(self):
        try:
            total = self.step_listbox.size()
            if total == 0:
                self.select_all_steps_var.set(False)
                return
            selected = len(self.step_listbox.curselection())
            self.select_all_steps_var.set(selected == total)
        except Exception:
            pass

    # Toggle select/deselect all steps based on the Checkbutton state.
    def toggle_select_all_steps(self):
        try:
            if self.select_all_steps_var.get():
                if self.step_listbox.size() > 0:
                    self.step_listbox.select_set(0, tk.END)
            else:
                if self.step_listbox.size() > 0:
                    self.step_listbox.select_clear(0, tk.END)
            self.update_plot()
        except Exception:
            pass

    # Update the Events Checkbutton state to reflect whether all events are selected.
    def update_select_all_events_state(self):
        try:
            total = self.event_listbox.size()
            if total == 0:
                self.select_all_events_var.set(False)
                return
            selected = len(self.event_listbox.curselection())
            self.select_all_events_var.set(selected == total)
        except Exception:
            pass

    # Update plot based on selections
    def update_plot(self):
        self.ax.clear() # Clear previous plot

        # Plot selected columns
        if self.df is not None:
            # Get selected columns from the listbox
            selected_indices = self.column_listbox.curselection()
            selected_columns = [self.column_listbox.get(i) for i in selected_indices]

            # Plot each selected column
            if selected_columns:
                for col in selected_columns:
                    self.ax.plot(self.df['datetime'], self.df[col], label=col)
                self.ax.legend()
            else:
                self.ax.text(
                    0.5, 0.5, "Choose selections from the list to plot data.",
                    ha='center', va='center', fontsize=16, color='gray', transform=self.ax.transAxes
                )

        # Plot alarms if loaded
        colors = itertools.cycle(plt.cm.tab10.colors)  # 10 distinct colors
        
        if self.alarms_df is not None:
            selected_alarm_indices = self.alarm_listbox.curselection()
            selected_alarms = [self.alarm_listbox.get(i) for i in selected_alarm_indices]

            for alarm_name, color in zip(selected_alarms, colors):
                subset = self.alarms_df[self.alarms_df['Message(s)'] == alarm_name]
                for t in subset['datetime']:
                    self.ax.axvline(t, color=color, linestyle='--', linewidth=1)
                # Add legend handle for this alarm type
                self.ax.plot([], [], color=color, linestyle='--', label=alarm_name)
            self.ax.legend()

        # Plot events if loaded
        if self.events_df is not None:
            selected_event_indices = self.event_listbox.curselection()
            selected_events = [self.event_listbox.get(i) for i in selected_event_indices]

            for event_name, color in zip(selected_events, colors):
                subset = self.events_df[self.events_df['Message(s)'] == event_name]
                for t in subset['datetime']:
                    self.ax.axvline(t, color=color, linestyle=':', linewidth=1)
                # Add legend handle for this event type
                self.ax.plot([], [], color=color, linestyle=':', label=event_name)
            self.ax.legend()

        # Plot steps if loaded
        if self.steps_df is not None:
            selected_step_indices = self.step_listbox.curselection()
            selected_steps = [self.step_listbox.get(i) for i in selected_step_indices]

            for step_name, color in zip(selected_steps, colors):
                subset = self.steps_df[self.steps_df['Message(s)'] == step_name]
                for t in subset['datetime']:
                    self.ax.axvline(t, color=color, linestyle='-.', linewidth=1.25)
                # Add legend handle for this step type
                self.ax.plot([], [], color=color, linestyle='-.', label=step_name)
            self.ax.legend()

        self.ax.set_title("HotTray Logs Visualization")
        self.ax.set_xlabel("Datetime")
        self.ax.set_ylabel("Value")

        self.fig.autofmt_xdate()

        self.cursor_annotation = self.ax.annotate(
            "",
            xy=(0, 0),
            xytext=(10, 10),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="w"),
            fontsize=9,
            color="black",
            visible=False
        )

        self.cursor_marker, = self.ax.plot(
            [], [],
            marker="o",
            markersize=6,
            color="black",
            visible=False
        )
        
        self.canvas.draw()
        
    # Find nearest data point to (x, y)
    def get_nearest_point(self, x, y):

        # Initialize
        min_dist = float("inf")
        nearest_x, nearest_y = None, None
        nearest_line = None

        # Iterate over all lines in the plot
        for line in self.ax.get_lines():
            # Get data
            xs = line.get_xdata()
            ys = line.get_ydata()

            # If there isn't enough data, skip
            if len(xs) < 2 or len(xs) != len(ys):
                continue

            # Convert datetimes to floats
            xs_num = mdates.date2num(xs)

            # Find nearest point
            idx = (abs(xs_num - x)).argmin()

            # Calculate distance squared
            dist = (xs_num[idx] - x)**2 + (ys[idx] - y)**2

            # Update nearest if needed
            if dist < min_dist:
                min_dist = dist
                nearest_x = xs_num[idx]
                nearest_y = ys[idx]
                nearest_line = line

        # Return nearest point
        return nearest_x, nearest_y, nearest_line

    # Show cursor values on mouse move
    def show_cursor_values(self, event):

        # Check if mouse is over the axes
        if event.inaxes != self.ax:
            self.cursor_annotation.set_visible(False)
            self.cursor_marker.set_visible(False)
            self.canvas.draw_idle()
            return
        
        # Get mouse position in data coordinates
        x_mouse = event.xdata
        y_mouse = event.ydata

        # Snap to nearest datapoint
        x_snap, y_snap, snap_line = self.get_nearest_point(x_mouse, y_mouse)

        # If no nearest point found, hide annotation and marker
        if x_snap is None:
            self.cursor_annotation.set_visible(False)
            self.cursor_marker.set_visible(False)
            self.canvas.draw_idle()
            return

        # Convert to datetime
        x_dt = mdates.num2date(x_snap).strftime("%Y-%m-%d %H:%M:%S")

        # Update text annotation
        self.cursor_annotation.xy = (x_snap, y_snap)
        self.cursor_annotation.set_text(f"{x_dt}, {y_snap:.2f}")
        self.cursor_annotation.set_visible(True)

        # Get color of the series
        series_color = snap_line.get_color()

        # Update marker
        self.cursor_marker.set_data([x_snap], [y_snap])
        self.cursor_marker.set_color(series_color)
        self.cursor_marker.set_visible(True)

        # Redraw canvas
        self.canvas.draw_idle()

    # Save plot as PDF
    def save_pdf(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Save Plot as PDF"
        )
        if file_path:
            self.fig.savefig(file_path)
            messagebox.showinfo("Saved", f"Plot saved as {file_path}")

    # Handle window close event
    def on_close(self):
        plt.close(self.fig)
        self.master.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CSVGrapherApp(root)
    root.mainloop()
