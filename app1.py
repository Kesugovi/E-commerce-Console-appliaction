import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import pandas as pd
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os

class EcommerceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("E-Commerce Sales Dashboard")
        self.root.geometry("1400x800")

        self.offset_x = 0
        self.offset_y = 0

        self.root.bind("<ButtonPress-1>", self.start_drag)
        self.root.bind("<B1-Motion>", self.drag_window)

        # Background image with compatibility for resampling filter
        image_path = r"C:\Users\hello\OneDrive\Documents\E-commerce\bg.jpeg"
        if not os.path.exists(image_path):
            messagebox.showwarning("Background Missing", f"Background image not found at:\n{image_path}")
        else:
            try:
                self.bg_image = Image.open(image_path)
                # choose appropriate resampling filter (ANTIALIAS was renamed)
                try:
                    resample_filter = Image.Resampling.LANCZOS
                except AttributeError:
                    resample_filter = Image.LANCZOS
                self.bg_image = self.bg_image.resize((1400, 800), resample_filter)
                self.bg_photo = ImageTk.PhotoImage(self.bg_image)
                self.bg_label = tk.Label(self.root, image=self.bg_photo)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            except Exception as e:
                messagebox.showerror("Image Error", f"Failed loading background image: {e}")

        self.file_path = None
        self.df = None

        self.init_upload_screen()

    def start_drag(self, event):
        self.offset_x = event.x_root
        self.offset_y = event.y_root

    def drag_window(self, event):
        x = event.x_root - self.offset_x + self.root.winfo_x()
        y = event.y_root - self.offset_y + self.root.winfo_y()
        self.root.geometry(f"+{x}+{y}")
        self.offset_x = event.x_root
        self.offset_y = event.y_root

    def init_upload_screen(self):
        for widget in self.root.winfo_children():
            # preserve background label if it exists
            if hasattr(self, "bg_label") and widget == self.bg_label:
                continue
            widget.destroy()

        self.upload_frame = tk.Frame(self.root, bg='white', bd=2)
        self.upload_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(self.upload_frame, text="Upload your E-commerce Dataset", font=("Arial", 16), bg='white').pack(pady=10)
        tk.Button(self.upload_frame, text="Load Dataset", bg="green", fg="white", command=self.load_file).pack()

        self.upload_frame.lift()

    def create_main_ui(self):
        for widget in self.root.winfo_children():
            if hasattr(self, "bg_label") and widget == self.bg_label:
                continue
            widget.destroy()

        canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        main_frame = tk.Frame(scrollable_frame, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True)

        left_frame = tk.LabelFrame(main_frame, text="Controls", padx=10, pady=10, bg="white")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        right_frame = tk.Frame(main_frame, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.output_log = tk.Text(left_frame, height=30, font=("Courier", 10))
        self.output_log.pack(fill=tk.BOTH, expand=True, pady=5)

        self.button_frame = tk.LabelFrame(left_frame, text="Actions", bg="white")
        self.button_frame.pack(pady=5, fill=tk.X)

        self.daily_sales_btn = tk.Button(self.button_frame, text="Show Daily Sales", bg="blue", fg="white", command=self.show_daily_sales)
        self.daily_sales_btn.grid(row=0, column=0, padx=5, pady=5)

        self.trend_chart_btn = tk.Button(self.button_frame, text="Show Trend Chart", bg="orange", fg="white", command=self.show_trend_chart)
        self.trend_chart_btn.grid(row=0, column=1, padx=5, pady=5)

        self.cluster_btn = tk.Button(self.button_frame, text="Customer Clustering", bg="brown", fg="white", command=self.cluster_and_plot)
        self.cluster_btn.grid(row=0, column=2, padx=5, pady=5)

        self.back_btn = tk.Button(left_frame, text="⬅ Back", bg="red", fg="white", command=self.init_upload_screen)
        self.back_btn.pack(pady=5, fill=tk.X)

        self.date_frame = tk.LabelFrame(left_frame, text="Date & Column Info", bg="white")
        self.date_frame.pack(pady=5, fill=tk.X)

        self.from_label = tk.Label(self.date_frame, text="From (YYYY-MM-DD):", bg="white")
        self.from_date = ttk.Combobox(self.date_frame)
        self.to_label = tk.Label(self.date_frame, text="To:", bg="white")
        self.to_date = ttk.Combobox(self.date_frame)

        self.column_combo = ttk.Combobox(self.date_frame)
        tk.Label(self.date_frame, text="🔎 Select Column:", bg="white").grid(row=1, column=0, padx=5, pady=5)
        self.column_combo.grid(row=1, column=1, padx=5, pady=5)
        self.show_unique_btn = tk.Button(self.date_frame, text="Show Unique Info", command=self.show_unique_info)
        self.show_unique_btn.grid(row=1, column=2, padx=5, pady=5)

        self.plot_frame = tk.Frame(right_frame)
        self.plot_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.setup_widgets_based_on_data()
        canvas.lift()

    def load_file(self):
        self.file_path = filedialog.askopenfilename(filetypes=[["CSV Files", "*.csv"]])
        if self.file_path:
            try:
                self.df = pd.read_csv(self.file_path)
            except Exception as e:
                messagebox.showerror("Load Error", f"Failed to read CSV: {e}")
                return

            self.date_col = self.auto_detect_date_column()
            self.amount_col = self.auto_detect_numeric_column()
            self.customer_col = self.auto_detect_customer_column()

            self.create_main_ui()

    def setup_widgets_based_on_data(self):
        if self.date_col:
            self.df[self.date_col] = pd.to_datetime(self.df[self.date_col], errors='coerce')
            self.df.dropna(subset=[self.date_col], inplace=True)
            dates_sorted = sorted(self.df[self.date_col].dt.strftime("%Y-%m-%d").unique())

            self.from_label.grid(row=0, column=0, padx=5, pady=5)
            self.from_date['values'] = dates_sorted
            self.from_date.set(dates_sorted[0])
            self.from_date.grid(row=0, column=1, padx=5, pady=5)

            self.to_label.grid(row=0, column=2, padx=5, pady=5)
            self.to_date['values'] = dates_sorted
            self.to_date.set(dates_sorted[-1])
            self.to_date.grid(row=0, column=3, padx=5, pady=5)
        else:
            self.date_frame.configure(height=10)
            self.from_label.grid_remove()
            self.from_date.grid_remove()
            self.to_label.grid_remove()
            self.to_date.grid_remove()

        self.column_combo['values'] = list(self.df.columns)

        self.output_log.insert(tk.END, f"\nLoaded dataset with {len(self.df)} rows\n")
        self.output_log.insert(tk.END, f"Detected Date Column: {self.date_col}, Amount Column: {self.amount_col}, Customer Column: {self.customer_col}\n")

    def show_unique_info(self):
        col = self.column_combo.get()
        if col and col in self.df.columns:
            unique_vals = self.df[col].dropna().unique()
            self.output_log.insert(tk.END, f"\nUnique values in {col} ({len(unique_vals)} unique):\n{unique_vals[:50]}\n")

    def auto_detect_date_column(self):
        for col in self.df.columns:
            try:
                parsed = pd.to_datetime(self.df[col], errors='coerce')
                if parsed.notna().sum() > len(self.df) * 0.5:
                    return col
            except:
                continue
        return None

    def auto_detect_numeric_column(self):
        numeric_cols = self.df.select_dtypes(include=['float64', 'int64']).columns
        return numeric_cols[-1] if len(numeric_cols) > 0 else None

    def auto_detect_customer_column(self):
        for col in self.df.columns:
            if self.df[col].nunique() > 5 and self.df[col].nunique() < len(self.df):
                return col
        return None

    def cluster_and_plot(self):
        if self.df is None:
            return

        try:
            if self.date_col:
                self.df[self.date_col] = pd.to_datetime(self.df[self.date_col])
        except:
            return

        from_val = self.from_date.get() if self.date_col else None
        to_val = self.to_date.get() if self.date_col else None
        df_filtered = self.df.copy()

        if from_val and to_val:
            mask = (df_filtered[self.date_col] >= from_val) & (df_filtered[self.date_col] <= to_val)
            df_filtered = df_filtered.loc[mask]

        grouped = df_filtered.groupby(self.customer_col)[self.amount_col].sum().reset_index()

        k = 3
        model = KMeans(n_clusters=k)
        grouped['Cluster'] = model.fit_predict(grouped[[self.amount_col]])

        centers = model.cluster_centers_.flatten()
        cluster_labels = {
            i: "High Spenders" if c == max(centers)
            else "Low Spenders" if c == min(centers)
            else "Mid Spenders"
            for i, c in enumerate(centers)
        }
        grouped['ClusterName'] = grouped['Cluster'].map(cluster_labels)

        self.plot_cluster(grouped)

    def plot_cluster(self, grouped):
        for widget in self.plot_frame.winfo_children():
            widget.destroy()

        fig, ax = plt.subplots(figsize=(10, 6))

        for label, data in grouped.groupby('ClusterName'):
            ax.bar(data[self.customer_col], data[self.amount_col], label=label)

        ax.set_title("Customer Clusters by Spending")
        ax.set_xlabel("Customer")
        ax.set_ylabel("Total Amount")
        ax.legend()

        canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def show_daily_sales(self):
        if self.df is None or not self.date_col:
            return

        for widget in self.plot_frame.winfo_children():
            widget.destroy()

        try:
            from_val = self.from_date.get()
            to_val = self.to_date.get()
            df_filtered = self.df.copy()

            if from_val and to_val:
                mask = (df_filtered[self.date_col] >= from_val) & (df_filtered[self.date_col] <= to_val)
                df_filtered = df_filtered.loc[mask]

            daily = df_filtered.groupby(self.date_col)[self.amount_col].sum().reset_index()

            self.output_log.insert(tk.END, f"\nDaily sales from {from_val} to {to_val} ({len(daily)} days):\n")
            self.output_log.insert(tk.END, f"{daily}\n")

            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(daily[self.date_col], daily[self.amount_col], marker='o')
            ax.set_title("Daily Sales Trend")
            ax.set_xlabel("Date")
            ax.set_ylabel("Sales Amount")

            canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        except Exception as e:
            self.output_log.insert(tk.END, f"\nError generating daily sales chart: {e}\n")

    def show_trend_chart(self):
        self.show_daily_sales()


if __name__ == '__main__':
    root = tk.Tk()
    app = EcommerceApp(root)
    root.mainloop()
