from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from labs.lab1.io_utils import (
    load_input_data,
    load_input_data_from_json_text,
    save_json_output,
    save_report_csv,
    scene_result_to_dict,
)
from labs.lab1.models import PointComputation, SceneInput, SceneResult
from labs.lab1.solver import solve_scene


def _format_float(value: float) -> str:
    return f"{value:.6f}"


def _format_vector(vector: tuple[float, ...]) -> str:
    return "(" + ", ".join(_format_float(component) for component in vector) + ")"


class LiveLightingApp:
    """Interactive GUI for live lighting recomputation."""

    def __init__(self, root: tk.Tk, initial_input_path: Path | None = None) -> None:
        self.root = root
        self.root.title("ЛР 1. Освещённость и яркость на треугольнике")
        self.root.geometry("1560x920")
        self.root.minsize(1200, 760)

        self.input_path = initial_input_path
        self.scene_input: SceneInput | None = None
        self.scene_result: SceneResult | None = None
        self._recompute_job: str | None = None

        self.status_var = tk.StringVar(value="Загрузите JSON или начните редактировать сцену.")
        self.summary_var = tk.StringVar(value="Нет рассчитанных данных.")
        self.normal_var = tk.StringVar(value="normal = -")

        self.editor = tk.Text()
        self.output_text = tk.Text()
        self.details_text = tk.Text()
        self.points_tree = ttk.Treeview()

        self._build_layout()
        self._load_initial_content()

    def _build_layout(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(self.root, padding=(12, 12, 12, 6))
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.columnconfigure(8, weight=1)

        ttk.Button(toolbar, text="Открыть JSON", command=self._open_input_file).grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Button(toolbar, text="Загрузить пример", command=self._load_sample_input).grid(
            row=0, column=1, padx=(0, 8)
        )
        ttk.Button(toolbar, text="Сохранить вход", command=self._save_input_file).grid(
            row=0, column=2, padx=(0, 8)
        )
        ttk.Button(toolbar, text="Экспорт JSON", command=self._export_output_json).grid(
            row=0, column=3, padx=(0, 8)
        )
        ttk.Button(toolbar, text="Экспорт CSV", command=self._export_report_csv).grid(
            row=0, column=4, padx=(0, 8)
        )
        ttk.Label(toolbar, textvariable=self.status_var, foreground="#184e77").grid(
            row=0, column=8, sticky="e"
        )

        main_pane = ttk.Panedwindow(self.root, orient=tk.HORIZONTAL)
        main_pane.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        left_frame = ttk.LabelFrame(main_pane, text="Входной JSON", padding=10)
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(1, weight=1)

        ttk.Label(
            left_frame,
            text="Редактируйте JSON. Пересчёт выполняется автоматически через короткую паузу.",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.editor = tk.Text(
            left_frame,
            wrap="none",
            undo=True,
            font=("Menlo", 12),
            background="#f8fafc",
            foreground="#1f2937",
            insertbackground="#1f2937",
        )
        editor_scroll_y = ttk.Scrollbar(left_frame, orient="vertical", command=self.editor.yview)
        editor_scroll_x = ttk.Scrollbar(left_frame, orient="horizontal", command=self.editor.xview)
        self.editor.configure(yscrollcommand=editor_scroll_y.set, xscrollcommand=editor_scroll_x.set)
        self.editor.grid(row=1, column=0, sticky="nsew")
        editor_scroll_y.grid(row=1, column=1, sticky="ns")
        editor_scroll_x.grid(row=2, column=0, sticky="ew")
        self.editor.bind("<KeyRelease>", self._schedule_recompute)
        self.editor.bind("<FocusOut>", self._schedule_recompute)

        right_frame = ttk.Frame(main_pane, padding=0)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        right_frame.rowconfigure(2, weight=1)

        summary_frame = ttk.LabelFrame(right_frame, text="Сводка", padding=10)
        summary_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        summary_frame.columnconfigure(0, weight=1)
        ttk.Label(summary_frame, textvariable=self.summary_var).grid(row=0, column=0, sticky="w")
        ttk.Label(summary_frame, textvariable=self.normal_var).grid(row=1, column=0, sticky="w", pady=(6, 0))

        points_frame = ttk.LabelFrame(right_frame, text="Точки", padding=10)
        points_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        points_frame.columnconfigure(0, weight=1)
        points_frame.rowconfigure(0, weight=1)

        columns = ("point_id", "local_point", "global_point", "L")
        self.points_tree = ttk.Treeview(points_frame, columns=columns, show="headings", height=10)
        self.points_tree.heading("point_id", text="ID")
        self.points_tree.heading("local_point", text="local_point")
        self.points_tree.heading("global_point", text="global_point")
        self.points_tree.heading("L", text="L(RGB)")
        self.points_tree.column("point_id", width=70, anchor="center")
        self.points_tree.column("local_point", width=180, anchor="w")
        self.points_tree.column("global_point", width=250, anchor="w")
        self.points_tree.column("L", width=250, anchor="w")
        points_scroll = ttk.Scrollbar(points_frame, orient="vertical", command=self.points_tree.yview)
        self.points_tree.configure(yscrollcommand=points_scroll.set)
        self.points_tree.grid(row=0, column=0, sticky="nsew")
        points_scroll.grid(row=0, column=1, sticky="ns")
        self.points_tree.bind("<<TreeviewSelect>>", self._handle_point_selection)

        notebook = ttk.Notebook(right_frame)
        notebook.grid(row=2, column=0, sticky="nsew")

        details_tab = ttk.Frame(notebook, padding=10)
        details_tab.columnconfigure(0, weight=1)
        details_tab.rowconfigure(0, weight=1)
        self.details_text = tk.Text(
            details_tab,
            wrap="word",
            font=("Menlo", 12),
            background="#fffdf7",
            foreground="#1f2937",
            state="disabled",
        )
        details_scroll = ttk.Scrollbar(details_tab, orient="vertical", command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scroll.set)
        self.details_text.grid(row=0, column=0, sticky="nsew")
        details_scroll.grid(row=0, column=1, sticky="ns")

        output_tab = ttk.Frame(notebook, padding=10)
        output_tab.columnconfigure(0, weight=1)
        output_tab.rowconfigure(0, weight=1)
        self.output_text = tk.Text(
            output_tab,
            wrap="none",
            font=("Menlo", 12),
            background="#f8fafc",
            foreground="#111827",
            state="disabled",
        )
        output_scroll_y = ttk.Scrollbar(output_tab, orient="vertical", command=self.output_text.yview)
        output_scroll_x = ttk.Scrollbar(output_tab, orient="horizontal", command=self.output_text.xview)
        self.output_text.configure(
            yscrollcommand=output_scroll_y.set,
            xscrollcommand=output_scroll_x.set,
        )
        self.output_text.grid(row=0, column=0, sticky="nsew")
        output_scroll_y.grid(row=0, column=1, sticky="ns")
        output_scroll_x.grid(row=1, column=0, sticky="ew")

        notebook.add(details_tab, text="Подробности по точке")
        notebook.add(output_tab, text="JSON результата")

        main_pane.add(left_frame, weight=3)
        main_pane.add(right_frame, weight=4)

    def _load_initial_content(self) -> None:
        if self.input_path is not None and self.input_path.exists():
            self._load_text_from_path(self.input_path)
            return
        self._load_sample_input()

    def _sample_input_path(self) -> Path:
        return Path(__file__).resolve().parent / "examples" / "sample_input.json"

    def _set_editor_text(self, text: str) -> None:
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", text)
        self._schedule_recompute()

    def _load_text_from_path(self, path: Path) -> None:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Ошибка чтения", str(exc))
            return
        self.input_path = path
        self._set_editor_text(text)

    def _open_input_file(self) -> None:
        filename = filedialog.askopenfilename(
            title="Открыть входной JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if filename:
            self._load_text_from_path(Path(filename))

    def _load_sample_input(self) -> None:
        self._load_text_from_path(self._sample_input_path())

    def _save_input_file(self) -> None:
        initial_name = self.input_path.name if self.input_path is not None else "scene_input.json"
        filename = filedialog.asksaveasfilename(
            title="Сохранить входной JSON",
            initialfile=initial_name,
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
        )
        if not filename:
            return
        try:
            Path(filename).write_text(self.editor.get("1.0", tk.END), encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Ошибка записи", str(exc))
            return
        self.status_var.set(f"Входной JSON сохранён: {filename}")

    def _default_output_path(self) -> Path:
        if self.input_path is not None:
            return self.input_path.with_name(f"{self.input_path.stem}_output.json")
        return Path.cwd() / "scene_output.json"

    def _export_output_json(self) -> None:
        if self.scene_result is None:
            messagebox.showwarning("Нет результата", "Сначала нужно получить корректный расчёт.")
            return
        filename = filedialog.asksaveasfilename(
            title="Сохранить JSON результата",
            initialfile=self._default_output_path().name,
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")],
        )
        if not filename:
            return
        save_json_output(Path(filename), self.scene_result)
        self.status_var.set(f"JSON результата сохранён: {filename}")

    def _export_report_csv(self) -> None:
        if self.scene_result is None:
            messagebox.showwarning("Нет результата", "Сначала нужно получить корректный расчёт.")
            return
        default_csv = self._default_output_path().with_name(f"{self._default_output_path().stem}_report.csv")
        filename = filedialog.asksaveasfilename(
            title="Сохранить CSV отчёт",
            initialfile=default_csv.name,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if not filename:
            return
        save_report_csv(Path(filename), self.scene_result)
        self.status_var.set(f"CSV отчёт сохранён: {filename}")

    def _schedule_recompute(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        if self._recompute_job is not None:
            self.root.after_cancel(self._recompute_job)
        self._recompute_job = self.root.after(350, self._recompute_scene)

    def _recompute_scene(self) -> None:
        self._recompute_job = None
        try:
            scene_input = load_input_data_from_json_text(self.editor.get("1.0", tk.END))
            scene_result = solve_scene(scene_input)
        except Exception as exc:  # noqa: BLE001 - GUI should keep running on invalid input.
            self.scene_input = None
            self.scene_result = None
            self.summary_var.set("Нет корректного результата.")
            self.normal_var.set("normal = -")
            self.status_var.set(f"Ошибка разбора/расчёта: {exc}")
            self._clear_points()
            self._set_readonly_text(
                self.details_text,
                "Исправьте JSON слева. После этого пересчёт выполнится автоматически.",
            )
            self._set_readonly_text(self.output_text, "{}")
            return

        self.scene_input = scene_input
        self.scene_result = scene_result
        self.status_var.set("Расчёт обновлён.")
        self.summary_var.set(
            f"Источников: {len(scene_input.lights)} | Точек: {len(scene_result.points)}"
        )
        self.normal_var.set(f"normal = {_format_vector(scene_result.normal)}")
        self._populate_points(scene_result)
        self._set_readonly_text(
            self.output_text,
            json.dumps(scene_result_to_dict(scene_result), indent=2, ensure_ascii=False),
        )

    def _clear_points(self) -> None:
        for item in self.points_tree.get_children():
            self.points_tree.delete(item)

    def _populate_points(self, result: SceneResult) -> None:
        previous_selection = self.points_tree.selection()
        selected_point_id = previous_selection[0] if previous_selection else "0"

        self._clear_points()
        for point in result.points:
            self.points_tree.insert(
                "",
                "end",
                iid=str(point.point_id),
                values=(
                    point.point_id,
                    _format_vector(point.local_point),
                    _format_vector(point.global_point),
                    _format_vector(point.L),
                ),
            )

        if result.points:
            if not self.points_tree.exists(selected_point_id):
                selected_point_id = str(result.points[0].point_id)
            self.points_tree.selection_set(selected_point_id)
            self.points_tree.focus(selected_point_id)
            self._show_point_details(result.points[int(selected_point_id)])
        else:
            self._set_readonly_text(self.details_text, "Точки отсутствуют.")

    def _handle_point_selection(self, _event: tk.Event[tk.Misc] | None = None) -> None:
        if self.scene_result is None:
            return
        selection = self.points_tree.selection()
        if not selection:
            return
        point_id = int(selection[0])
        self._show_point_details(self.scene_result.points[point_id])

    def _show_point_details(self, point: PointComputation) -> None:
        lines = [
            f"point_id = {point.point_id}",
            f"local_point = {_format_vector(point.local_point)}",
            f"global_point = {_format_vector(point.global_point)}",
            f"L = {_format_vector(point.L)}",
            "",
        ]

        for light in point.lights:
            lines.extend(
                [
                    f"light[{light.name}]",
                    f"  s = {_format_vector(light.s)}",
                    f"  R2 = {_format_float(light.R2)}",
                    f"  cos_alpha = {_format_float(light.cos_alpha)}",
                    f"  cos_alpha_clamped = {_format_float(light.cos_alpha_clamped)}",
                    f"  cos_theta = {_format_float(light.cos_theta)}",
                    f"  cos_theta_clamped = {_format_float(light.cos_theta_clamped)}",
                    f"  I = {_format_vector(light.I)}",
                    f"  E = {_format_vector(light.E)}",
                    f"  h = {_format_vector(light.h) if light.h is not None else 'None'}",
                    f"  h_dot_n = {_format_float(light.h_dot_n)}",
                    f"  h_dot_n_clamped = {_format_float(light.h_dot_n_clamped)}",
                    f"  brdf = {_format_vector(light.brdf)}",
                    "  luminance_contribution = "
                    f"{_format_vector(light.luminance_contribution)}",
                    f"  distance_too_small = {light.distance_too_small}",
                    f"  half_vector_degenerate = {light.half_vector_degenerate}",
                    "",
                ]
            )

        self._set_readonly_text(self.details_text, "\n".join(lines).strip())

    def _set_readonly_text(self, widget: tk.Text, text: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)
        widget.configure(state="disabled")


def launch_gui(initial_input_path: Path | None = None) -> None:
    """Start the interactive GUI application."""

    root = tk.Tk()
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    LiveLightingApp(root, initial_input_path=initial_input_path)
    root.mainloop()
