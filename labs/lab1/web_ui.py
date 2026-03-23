from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from labs.lab1.io_utils import (
    load_input_data,
    load_input_data_from_json_text,
    scene_result_to_dict,
)
from labs.lab1.solver import solve_scene


def _sample_input_path() -> Path:
    return Path(__file__).resolve().parent / "examples" / "sample_input.json"


def _load_initial_scene_text(initial_input_path: Path | None) -> str:
    if initial_input_path is not None:
        return initial_input_path.read_text(encoding="utf-8")
    sample_path = _sample_input_path()
    if sample_path.exists():
        return sample_path.read_text(encoding="utf-8")
    return "{}"


def _build_html(initial_scene_text: str) -> str:
    initial_json = json.dumps(initial_scene_text, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ЛР 1. Освещённость и яркость</title>
  <style>
    :root {{
      --bg: #f3f6f4;
      --panel: #fffdf8;
      --ink: #1e293b;
      --muted: #52606d;
      --accent: #1d6f5f;
      --accent-strong: #145547;
      --accent-soft: #dff3eb;
      --accent-glow: rgba(29, 111, 95, 0.18);
      --line: #d7e3dd;
      --warn: #8a2d1c;
      --warn-bg: #fde8e4;
      --ok-bg: #e2f6ea;
      --wait-bg: #eef7f2;
      --shadow: 0 18px 50px rgba(35, 52, 62, 0.12);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "SF Pro Text", "Segoe UI", sans-serif;
      background:
        radial-gradient(circle at top left, rgba(29,111,95,0.10), transparent 28%),
        linear-gradient(180deg, #f7faf8 0%, var(--bg) 100%);
      color: var(--ink);
    }}
    .page {{
      padding: 20px;
      display: grid;
      grid-template-columns: minmax(360px, 40%) 1fr;
      gap: 18px;
      height: 100vh;
      overflow: hidden;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 18px;
      box-shadow: var(--shadow);
      overflow: hidden;
      min-height: 0;
      display: flex;
      flex-direction: column;
    }}
    .panel-head {{
      padding: 16px 18px 12px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(180deg, rgba(223,243,235,0.7), rgba(255,253,248,0));
    }}
    h1, h2, h3, p {{ margin: 0; }}
    h1 {{
      font-size: 28px;
      letter-spacing: -0.02em;
      margin-bottom: 8px;
    }}
    .sub {{
      color: var(--muted);
      line-height: 1.45;
    }}
    .controls {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      margin-top: 14px;
    }}
    .form-scroll {{
      flex: 1;
      min-height: 0;
      overflow: auto;
      padding: 14px 18px 18px;
    }}
    .form-stack {{
      display: grid;
      gap: 14px;
    }}
    .section-card {{
      border: 1px solid var(--line);
      border-radius: 16px;
      background: linear-gradient(180deg, #fffefb, #f7fbf9);
      overflow: hidden;
    }}
    .section-head {{
      padding: 14px 16px 10px;
      border-bottom: 1px solid var(--line);
      background: rgba(223,243,235,0.45);
    }}
    .section-title {{
      font-size: 17px;
      font-weight: 700;
      margin-bottom: 4px;
    }}
    .section-sub {{
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
    }}
    .section-body {{
      padding: 14px 16px 16px;
      display: grid;
      gap: 14px;
    }}
    .field-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
    }}
    .field-grid.two {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .field-grid.one {{
      grid-template-columns: 1fr;
    }}
    .vector-box, .scalar-box, .list-card {{
      border: 1px solid var(--line);
      border-radius: 14px;
      background: #ffffff;
      padding: 12px;
    }}
    .box-title {{
      font-weight: 700;
      margin-bottom: 4px;
    }}
    .box-sub {{
      color: var(--muted);
      font-size: 12px;
      line-height: 1.4;
      margin-bottom: 10px;
    }}
    .vector-row {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 8px;
    }}
    .scalar-row {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px;
    }}
    .mini-field {{
      display: grid;
      gap: 5px;
    }}
    .mini-label {{
      font-size: 12px;
      color: var(--muted);
      font-weight: 600;
    }}
    input[type="number"], textarea.json-preview {{
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 9px 10px;
      font: 13px/1.4 "SF Pro Text", "Segoe UI", sans-serif;
      color: var(--ink);
      background: #fbfdfc;
      outline: none;
      transition: border-color 160ms ease, box-shadow 160ms ease, background 160ms ease;
    }}
    input[type="number"]:focus {{
      border-color: var(--accent);
      box-shadow: 0 0 0 3px var(--accent-glow);
      background: #ffffff;
    }}
    .collection {{
      display: grid;
      gap: 12px;
    }}
    .list-card {{
      padding: 0;
      overflow: hidden;
    }}
    .list-card-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      padding: 12px 12px 10px;
      border-bottom: 1px solid var(--line);
      background: #f7fbf9;
    }}
    .list-card-body {{
      padding: 12px;
      display: grid;
      gap: 12px;
    }}
    .remove-btn {{
      padding: 8px 12px;
      background: #f3e9e6;
      color: #7c3021;
      box-shadow: none;
    }}
    .remove-btn:hover {{
      background: #edd9d4;
      transform: none;
      box-shadow: none;
    }}
    .section-actions {{
      display: flex;
      justify-content: flex-start;
      gap: 10px;
      flex-wrap: wrap;
    }}
    button {{
      appearance: none;
      border: 0;
      border-radius: 999px;
      padding: 10px 16px;
      background: var(--accent);
      color: white;
      font-weight: 600;
      cursor: pointer;
      transition:
        transform 140ms ease,
        box-shadow 180ms ease,
        background 180ms ease,
        opacity 180ms ease;
      box-shadow: 0 8px 20px rgba(29, 111, 95, 0.18);
    }}
    button:hover {{
      transform: translateY(-1px);
      box-shadow: 0 12px 26px rgba(29, 111, 95, 0.22);
      background: var(--accent-strong);
    }}
    button:active,
    button.pressed {{
      transform: translateY(1px) scale(0.985);
      box-shadow: 0 4px 12px rgba(29, 111, 95, 0.14);
    }}
    button.secondary {{
      background: #e9f0ec;
      color: var(--ink);
      box-shadow: 0 8px 18px rgba(82, 96, 109, 0.10);
    }}
    button.secondary:hover {{
      background: #dde9e3;
    }}
    .right {{
      display: grid;
      grid-template-rows: minmax(220px, 1fr) minmax(260px, 1.15fr);
      gap: 18px;
      min-height: 0;
    }}
    .meta-grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-top: 14px;
    }}
    .card {{
      background: linear-gradient(180deg, #f6fbf8, #eef7f2);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 14px;
    }}
    .card .label {{
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 6px;
    }}
    .card .value {{
      font-size: 18px;
      font-weight: 700;
    }}
    .status {{
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 14px 18px 16px;
      color: var(--accent);
      font-weight: 600;
      transition: background 180ms ease, color 180ms ease;
    }}
    .status-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 0 0 rgba(29, 111, 95, 0.35);
    }}
    .status.waiting {{
      background: var(--wait-bg);
    }}
    .status.waiting .status-dot {{
      animation: pulse 1.2s ease-in-out infinite;
    }}
    .status.dirty {{
      background: #f5f8de;
      color: #6b6300;
    }}
    .status.dirty .status-dot {{
      background: #b59f00;
      animation: pulse 0.9s ease-in-out infinite;
    }}
    .status.success {{
      background: var(--ok-bg);
      color: var(--accent-strong);
    }}
    .status.success .status-dot {{
      background: var(--accent);
      animation: settle 420ms ease;
    }}
    .status.error {{
      color: var(--warn);
      background: var(--warn-bg);
    }}
    .status.error .status-dot {{
      background: var(--warn);
    }}
    .table-wrap, .details-wrap, .json-wrap {{
      padding: 14px 18px 18px;
      overflow: auto;
      height: 100%;
      min-height: 0;
    }}
    .table-panel {{
      flex: 1;
      min-height: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 10px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    tr.selected {{
      background: var(--accent-soft);
      animation: flashRow 260ms ease;
    }}
    .point-row {{ cursor: pointer; }}
    .workspace {{
      display: grid;
      grid-template-rows: auto minmax(0, 1fr);
      min-height: 0;
      flex: 1;
    }}
    .tabs {{
      display: flex;
      gap: 8px;
      padding: 12px 18px 0;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(180deg, rgba(223,243,235,0.45), rgba(255,253,248,0));
    }}
    .tab-btn {{
      border-radius: 12px 12px 0 0;
      padding: 10px 14px;
      background: transparent;
      color: var(--muted);
      box-shadow: none;
      border-bottom: 2px solid transparent;
    }}
    .tab-btn:hover {{
      background: rgba(223,243,235,0.8);
      color: var(--ink);
      transform: none;
      box-shadow: none;
    }}
    .tab-btn.active {{
      color: var(--accent-strong);
      border-bottom-color: var(--accent);
      background: rgba(223,243,235,0.9);
    }}
    .tab-panel {{
      display: none;
      min-height: 0;
      height: 100%;
    }}
    .tab-panel.active {{
      display: block;
      animation: fadeInUp 220ms ease;
    }}
    .details-wrap {{
      font: 13px/1.55 "SF Mono", "Menlo", monospace;
      white-space: pre-wrap;
      background: #fffefb;
    }}
    .json-wrap {{
      font: 13px/1.55 "SF Mono", "Menlo", monospace;
      white-space: pre;
      background: #f8fbfa;
    }}
    .footer-note {{
      padding: 0 18px 18px;
      color: var(--muted);
      font-size: 13px;
    }}
    .flash-panel {{
      animation: panelFlash 380ms ease;
    }}
    @keyframes pulse {{
      0% {{ box-shadow: 0 0 0 0 rgba(29, 111, 95, 0.28); }}
      70% {{ box-shadow: 0 0 0 10px rgba(29, 111, 95, 0); }}
      100% {{ box-shadow: 0 0 0 0 rgba(29, 111, 95, 0); }}
    }}
    @keyframes settle {{
      0% {{ transform: scale(0.75); opacity: 0.5; }}
      60% {{ transform: scale(1.2); opacity: 1; }}
      100% {{ transform: scale(1); }}
    }}
    @keyframes fadeInUp {{
      from {{ opacity: 0; transform: translateY(8px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes panelFlash {{
      0% {{ box-shadow: 0 0 0 0 rgba(29, 111, 95, 0); }}
      30% {{ box-shadow: 0 0 0 3px rgba(29, 111, 95, 0.18); }}
      100% {{ box-shadow: 0 0 0 0 rgba(29, 111, 95, 0); }}
    }}
    @keyframes flashRow {{
      from {{ background: #f3fbf7; }}
      to {{ background: var(--accent-soft); }}
    }}
    @media (max-width: 1100px) {{
      .page {{
        grid-template-columns: 1fr;
        height: auto;
        overflow: auto;
      }}
      .right {{
        grid-template-rows: 420px 420px;
      }}
      .field-grid,
      .field-grid.two,
      .vector-row,
      .scalar-row,
      .meta-grid {{
        grid-template-columns: 1fr;
      }}
    }}
  </style>
</head>
<body>
  <div class="page">
    <section class="panel">
      <div class="panel-head">
        <h1>Параметры сцены</h1>
        <p class="sub">Задайте геометрию, источники света, параметры поверхности и точки. После изменения пересчёт выполняется автоматически.</p>
        <div class="controls">
          <button id="recompute-btn">Пересчитать сейчас</button>
          <button class="secondary" id="sample-btn">Загрузить пример</button>
          <button class="secondary" id="download-json-btn">Скачать результат JSON</button>
          <button class="secondary" id="download-csv-btn">Скачать CSV</button>
        </div>
      </div>
      <div class="form-scroll">
        <div class="form-stack" id="form-root"></div>
      </div>
    </section>

    <section class="right">
      <section class="panel table-panel">
        <div class="panel-head">
          <h2>Точки и итоговая яркость</h2>
          <p class="sub">Нажмите на строку, чтобы увидеть все промежуточные вычисления.</p>
          <div class="meta-grid">
            <div class="card">
              <div class="label">Нормаль</div>
              <div class="value" id="normal-value">-</div>
            </div>
            <div class="card">
              <div class="label">Источники</div>
              <div class="value" id="lights-count">-</div>
            </div>
            <div class="card">
              <div class="label">Точки</div>
              <div class="value" id="points-count">-</div>
            </div>
          </div>
        </div>
        <div class="status waiting" id="status">
          <span class="status-dot" id="status-dot"></span>
          <span id="status-text">Ожидание расчёта.</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>local_point</th>
                <th>global_point</th>
                <th>L(RGB)</th>
              </tr>
            </thead>
            <tbody id="points-body"></tbody>
          </table>
        </div>
      </section>

      <section class="panel workspace">
        <div class="tabs">
          <button class="tab-btn active" data-tab="details-panel-wrap">Подробности по точке</button>
          <button class="tab-btn" data-tab="json-panel-wrap">JSON результата</button>
        </div>
        <div class="tab-panel active" id="details-panel-wrap">
          <div class="details-wrap" id="details-panel">Нет выбранной точки.</div>
        </div>
        <div class="tab-panel" id="json-panel-wrap">
          <div class="json-wrap" id="result-json">{{}}</div>
          <div class="footer-note">Результат соответствует тому же расчёту, что и CLI.</div>
        </div>
      </section>
    </section>
  </div>

  <script>
    const initialSceneText = {initial_json};
    const formRoot = document.getElementById("form-root");
    const statusEl = document.getElementById("status");
    const statusTextEl = document.getElementById("status-text");
    const normalEl = document.getElementById("normal-value");
    const lightsCountEl = document.getElementById("lights-count");
    const pointsCountEl = document.getElementById("points-count");
    const pointsBody = document.getElementById("points-body");
    const detailsPanel = document.getElementById("details-panel");
    const resultJsonEl = document.getElementById("result-json");
    const buttons = Array.from(document.querySelectorAll("button"));
    const summaryCards = Array.from(document.querySelectorAll(".card"));
    const tableWrap = document.querySelector(".table-wrap");
    const tabButtons = Array.from(document.querySelectorAll(".tab-btn"));
    const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));
    const detailLabels = {{
      point_id: "Идентификатор точки",
      local_point: "Локальные координаты точки",
      global_point: "Глобальные координаты точки",
      L: "Итоговая яркость L(RGB)",
      s: "Вектор от источника к точке",
      R2: "Квадрат расстояния R^2",
      cos_alpha: "cos(alpha), угол между s и нормалью",
      cos_alpha_clamped: "max(0, cos(alpha))",
      cos_theta: "cos(theta), угол между s и осью источника",
      cos_theta_clamped: "max(0, cos(theta))",
      I: "Сила излучения I(RGB, s)",
      E: "Освещённость E(RGB, PT)",
      h: "Средний вектор h",
      h_dot_n: "Скалярное произведение h·N",
      h_dot_n_clamped: "max(0, h·N)",
      brdf: "Значение BRDF f(RGB, PT, v, s)",
      luminance_contribution: "Вклад источника в яркость",
      distance_too_small: "Флаг слишком малого расстояния",
      half_vector_degenerate: "Флаг вырожденного полувектора"
    }};

    let debounceTimer = null;
    let lastResult = null;
    let selectedPointId = 0;
    let activeRequestId = 0;
    let sceneState = JSON.parse(initialSceneText);

    function fmt(value) {{
      return Number(value).toFixed(6);
    }}

    function fmtVector(vector) {{
      return "(" + vector.map(fmt).join(", ") + ")";
    }}

    function flashElement(element) {{
      element.classList.remove("flash-panel");
      void element.offsetWidth;
      element.classList.add("flash-panel");
    }}

    function setStatus(message, mode = "waiting") {{
      statusTextEl.textContent = message;
      statusEl.className = `status ${{mode}}`;
    }}

    function animateButton(button) {{
      button.classList.add("pressed");
      setTimeout(() => button.classList.remove("pressed"), 180);
    }}

    function cloneScene(scene) {{
      return JSON.parse(JSON.stringify(scene));
    }}

    function numberValue(value) {{
      const parsed = Number(value);
      return Number.isFinite(parsed) ? parsed : 0;
    }}

    function vectorInput(label, meaning, values, onChange) {{
      return `
        <div class="vector-box">
          <div class="box-title">${{label}}</div>
          <div class="box-sub">${{meaning}}</div>
          <div class="vector-row">
            ${{["x", "y", "z"].map((axis, index) => `
              <label class="mini-field">
                <span class="mini-label">${{axis}}</span>
                <input type="number" step="any" value="${{values[index]}}" data-vector-index="${{index}}" />
              </label>
            `).join("")}}
          </div>
        </div>
      `;
    }}

    function rgbInput(label, meaning, values) {{
      return `
        <div class="vector-box">
          <div class="box-title">${{label}}</div>
          <div class="box-sub">${{meaning}}</div>
          <div class="vector-row">
            ${{["R", "G", "B"].map((channel, index) => `
              <label class="mini-field">
                <span class="mini-label">${{channel}}</span>
                <input type="number" step="any" value="${{values[index]}}" data-rgb-index="${{index}}" />
              </label>
            `).join("")}}
          </div>
        </div>
      `;
    }}

    function pointInput(point, index) {{
      return `
        <div class="list-card" data-point-index="${{index}}">
          <div class="list-card-head">
            <div>
              <div class="box-title">Точка #${{index + 1}}</div>
              <div class="box-sub"><code>points_local</code> — локальные координаты точки на плоскости треугольника</div>
            </div>
            <button type="button" class="secondary remove-btn" data-remove-point="${{index}}">Удалить</button>
          </div>
          <div class="list-card-body">
            <div class="field-grid two">
              <label class="mini-field">
                <span class="mini-label">x — смещение вдоль направления P1 - P0</span>
                <input type="number" step="any" value="${{point[0]}}" data-point-x="${{index}}" />
              </label>
              <label class="mini-field">
                <span class="mini-label">y — смещение вдоль направления P2 - P0</span>
                <input type="number" step="any" value="${{point[1]}}" data-point-y="${{index}}" />
              </label>
            </div>
          </div>
        </div>
      `;
    }}

    function lightCard(light, index) {{
      return `
        <div class="list-card" data-light-index="${{index}}">
          <div class="list-card-head">
            <div>
              <div class="box-title">Источник света #${{index + 1}} (${{light.name}})</div>
              <div class="box-sub"><code>name</code> — имя источника, <code>I0</code> — сила излучения, <code>O</code> — ось источника, <code>PL</code> — координаты источника</div>
            </div>
            <button type="button" class="secondary remove-btn" data-remove-light="${{index}}">Удалить</button>
          </div>
          <div class="list-card-body">
            <div class="field-grid one">
              <label class="mini-field">
                <span class="mini-label">name — имя источника света</span>
                <input type="text" value="${{light.name}}" data-light-name="${{index}}" style="width:100%; border:1px solid var(--line); border-radius:10px; padding:9px 10px; font:13px/1.4 'SF Pro Text', 'Segoe UI', sans-serif; background:#fbfdfc;" />
              </label>
            </div>
            <div class="field-grid">
              <div class="rgb-holder" data-rgb-group="${{index}}-I0">
                ${{rgbInput("I0", "Сила излучения источника вдоль его оси O в каналах RGB", light.I0)}}
              </div>
              <div class="vector-holder" data-light-vector="${{index}}-O">
                ${{vectorInput("O", "Направление оси источника света", light.O)}}
              </div>
              <div class="vector-holder" data-light-vector="${{index}}-PL">
                ${{vectorInput("PL", "Положение источника света в пространстве", light.PL)}}
              </div>
            </div>
          </div>
        </div>
      `;
    }}

    function buildForm() {{
      formRoot.innerHTML = `
        <section class="section-card">
          <div class="section-head">
            <div class="section-title">Треугольник</div>
            <div class="section-sub">Вершины поверхности, на которой выполняется расчёт.</div>
          </div>
          <div class="section-body">
            <div class="field-grid">
              <div data-triangle-vector="P0">${{vectorInput("P0", "Первая вершина треугольника", sceneState.triangle.P0)}}</div>
              <div data-triangle-vector="P1">${{vectorInput("P1", "Вторая вершина треугольника", sceneState.triangle.P1)}}</div>
              <div data-triangle-vector="P2">${{vectorInput("P2", "Третья вершина треугольника", sceneState.triangle.P2)}}</div>
            </div>
          </div>
        </section>

        <section class="section-card">
          <div class="section-head">
            <div class="section-title">Источники света</div>
            <div class="section-sub">Для каждого источника задаются имя, сила излучения и направление.</div>
          </div>
          <div class="section-body">
            <div class="collection" id="lights-list">
              ${{sceneState.lights.map((light, index) => lightCard(light, index)).join("")}}
            </div>
            <div class="section-actions">
              <button type="button" class="secondary" id="add-light-btn">Добавить источник</button>
            </div>
          </div>
        </section>

        <section class="section-card">
          <div class="section-head">
            <div class="section-title">Поверхность и наблюдение</div>
            <div class="section-sub">Параметры цвета поверхности, BRDF и направления наблюдателя.</div>
          </div>
          <div class="section-body">
            <div class="field-grid">
              <div data-surface-rgb="K">${{rgbInput("K", "Цвет поверхности в каналах RGB", sceneState.surface.K)}}</div>
              <div class="scalar-box">
                <div class="box-title">kd, ks, ke</div>
                <div class="box-sub">Коэффициенты диффузной и зеркальной составляющих, а также ширина блика.</div>
                <div class="scalar-row">
                  <label class="mini-field">
                    <span class="mini-label">kd — коэффициент диффузного отражения</span>
                    <input type="number" step="any" value="${{sceneState.surface.kd}}" data-surface-scalar="kd" />
                  </label>
                  <label class="mini-field">
                    <span class="mini-label">ks — коэффициент зеркального отражения</span>
                    <input type="number" step="any" value="${{sceneState.surface.ks}}" data-surface-scalar="ks" />
                  </label>
                  <label class="mini-field">
                    <span class="mini-label">ke — показатель степени в зеркальном члене</span>
                    <input type="number" step="any" value="${{sceneState.surface.ke}}" data-surface-scalar="ke" />
                  </label>
                </div>
              </div>
              <div data-view-vector="V">${{vectorInput("V", "Направление наблюдения от наблюдателя к поверхности", sceneState.view.V)}}</div>
            </div>
          </div>
        </section>

        <section class="section-card">
          <div class="section-head">
            <div class="section-title">Точки на поверхности</div>
            <div class="section-sub">Набор локальных точек, в которых вычисляется освещённость и яркость.</div>
          </div>
          <div class="section-body">
            <div class="collection" id="points-list">
              ${{sceneState.points_local.map((point, index) => pointInput(point, index)).join("")}}
            </div>
            <div class="section-actions">
              <button type="button" class="secondary" id="add-point-btn">Добавить точку</button>
            </div>
          </div>
        </section>
      `;

      bindFormEvents();
    }}

    function updateVector(target, index, value) {{
      target[index] = numberValue(value);
      scheduleRecompute();
    }}

    function bindVectorGroup(container, target) {{
      container.querySelectorAll('input[type="number"]').forEach(input => {{
        input.addEventListener("input", () => {{
          updateVector(target, Number(input.dataset.vectorIndex ?? input.dataset.rgbIndex), input.value);
        }});
      }});
    }}

    function bindFormEvents() {{
      ["P0", "P1", "P2"].forEach(key => {{
        const container = formRoot.querySelector(`[data-triangle-vector="${{key}}"]`);
        bindVectorGroup(container, sceneState.triangle[key]);
      }});

      const surfaceRgb = formRoot.querySelector('[data-surface-rgb="K"]');
      bindVectorGroup(surfaceRgb, sceneState.surface.K);

      const viewVector = formRoot.querySelector('[data-view-vector="V"]');
      bindVectorGroup(viewVector, sceneState.view.V);

      formRoot.querySelectorAll("[data-surface-scalar]").forEach(input => {{
        input.addEventListener("input", () => {{
          sceneState.surface[input.dataset.surfaceScalar] = numberValue(input.value);
          scheduleRecompute();
        }});
      }});

      sceneState.lights.forEach((light, index) => {{
        const nameInput = formRoot.querySelector(`[data-light-name="${{index}}"]`);
        nameInput.addEventListener("input", () => {{
          sceneState.lights[index].name = nameInput.value || `L${{index + 1}}`;
          scheduleRecompute();
        }});

        const i0Holder = formRoot.querySelector(`[data-rgb-group="${{index}}-I0"]`);
        bindVectorGroup(i0Holder, sceneState.lights[index].I0);

        const oHolder = formRoot.querySelector(`[data-light-vector="${{index}}-O"]`);
        bindVectorGroup(oHolder, sceneState.lights[index].O);

        const plHolder = formRoot.querySelector(`[data-light-vector="${{index}}-PL"]`);
        bindVectorGroup(plHolder, sceneState.lights[index].PL);
      }});

      sceneState.points_local.forEach((point, index) => {{
        const xInput = formRoot.querySelector(`[data-point-x="${{index}}"]`);
        const yInput = formRoot.querySelector(`[data-point-y="${{index}}"]`);
        xInput.addEventListener("input", () => {{
          sceneState.points_local[index][0] = numberValue(xInput.value);
          scheduleRecompute();
        }});
        yInput.addEventListener("input", () => {{
          sceneState.points_local[index][1] = numberValue(yInput.value);
          scheduleRecompute();
        }});
      }});

      formRoot.querySelectorAll("[data-remove-light]").forEach(button => {{
        button.addEventListener("click", () => {{
          if (sceneState.lights.length <= 1) {{
            setStatus("Нужно оставить хотя бы один источник света.", "error");
            return;
          }}
          sceneState.lights.splice(Number(button.dataset.removeLight), 1);
          buildForm();
          scheduleRecompute();
        }});
      }});

      formRoot.querySelectorAll("[data-remove-point]").forEach(button => {{
        button.addEventListener("click", () => {{
          if (sceneState.points_local.length <= 1) {{
            setStatus("Нужно оставить хотя бы одну точку.", "error");
            return;
          }}
          sceneState.points_local.splice(Number(button.dataset.removePoint), 1);
          buildForm();
          scheduleRecompute();
        }});
      }});

      document.getElementById("add-light-btn").addEventListener("click", () => {{
        sceneState.lights.push({{
          name: `L${{sceneState.lights.length + 1}}`,
          I0: [100.0, 100.0, 100.0],
          O: [0.0, 0.0, -1.0],
          PL: [0.0, 0.0, 1.0]
        }});
        buildForm();
        scheduleRecompute();
      }});

      document.getElementById("add-point-btn").addEventListener("click", () => {{
        sceneState.points_local.push([0.0, 0.0]);
        buildForm();
        scheduleRecompute();
      }});
    }}

    function buildSceneText() {{
      return JSON.stringify(sceneState, null, 2);
    }}

    function buildDetails(point) {{
      const lines = [
        `${{detailLabels.point_id}}: ${{point.point_id}}`,
        `${{detailLabels.local_point}}: ${{fmtVector(point.local_point)}}`,
        `${{detailLabels.global_point}}: ${{fmtVector(point.global_point)}}`,
        `${{detailLabels.L}}: ${{fmtVector(point.L)}}`,
        ""
      ];

      for (const light of point.lights) {{
        lines.push(`Источник света: ${{light.name}}`);
        lines.push(`  s: ${{fmtVector(light.s)}}`);
        lines.push(`    ${{detailLabels.s}}`);
        lines.push(`  R2: ${{fmt(light.R2)}}`);
        lines.push(`    ${{detailLabels.R2}}`);
        lines.push(`  cos_alpha: ${{fmt(light.cos_alpha)}}`);
        lines.push(`    ${{detailLabels.cos_alpha}}`);
        lines.push(`  cos_alpha_clamped: ${{fmt(light.cos_alpha_clamped)}}`);
        lines.push(`    ${{detailLabels.cos_alpha_clamped}}`);
        lines.push(`  cos_theta: ${{fmt(light.cos_theta)}}`);
        lines.push(`    ${{detailLabels.cos_theta}}`);
        lines.push(`  cos_theta_clamped: ${{fmt(light.cos_theta_clamped)}}`);
        lines.push(`    ${{detailLabels.cos_theta_clamped}}`);
        lines.push(`  I: ${{fmtVector(light.I)}}`);
        lines.push(`    ${{detailLabels.I}}`);
        lines.push(`  E: ${{fmtVector(light.E)}}`);
        lines.push(`    ${{detailLabels.E}}`);
        lines.push(`  h: ${{light.h ? fmtVector(light.h) : "None"}}`);
        lines.push(`    ${{detailLabels.h}}`);
        lines.push(`  h_dot_n: ${{fmt(light.h_dot_n)}}`);
        lines.push(`    ${{detailLabels.h_dot_n}}`);
        lines.push(`  h_dot_n_clamped: ${{fmt(light.h_dot_n_clamped)}}`);
        lines.push(`    ${{detailLabels.h_dot_n_clamped}}`);
        lines.push(`  brdf: ${{fmtVector(light.brdf)}}`);
        lines.push(`    ${{detailLabels.brdf}}`);
        lines.push(`  luminance_contribution: ${{fmtVector(light.luminance_contribution)}}`);
        lines.push(`    ${{detailLabels.luminance_contribution}}`);
        lines.push(`  distance_too_small: ${{light.distance_too_small}}`);
        lines.push(`    ${{detailLabels.distance_too_small}}`);
        lines.push(`  half_vector_degenerate: ${{light.half_vector_degenerate}}`);
        lines.push(`    ${{detailLabels.half_vector_degenerate}}`);
        lines.push("");
      }}
      return lines.join("\\n").trim();
    }}

    function renderPoints(result) {{
      pointsBody.innerHTML = "";
      if (!result.points.length) {{
        detailsPanel.textContent = "Точки отсутствуют.";
        return;
      }}

      if (!result.points.some(point => point.point_id === selectedPointId)) {{
        selectedPointId = result.points[0].point_id;
      }}

      for (const point of result.points) {{
        const row = document.createElement("tr");
        row.className = "point-row" + (point.point_id === selectedPointId ? " selected" : "");
        row.innerHTML = `
          <td>${{point.point_id}}</td>
          <td>${{fmtVector(point.local_point)}}</td>
          <td>${{fmtVector(point.global_point)}}</td>
          <td>${{fmtVector(point.L)}}</td>
        `;
        row.addEventListener("click", () => {{
          selectedPointId = point.point_id;
          renderPoints(result);
        }});
        pointsBody.appendChild(row);
      }}

      const selectedPoint = result.points.find(point => point.point_id === selectedPointId);
      detailsPanel.textContent = buildDetails(selectedPoint);
    }}

    function renderResult(payload) {{
      const result = payload.result;
      lastResult = result;
      normalEl.textContent = fmtVector(result.normal);
      lightsCountEl.textContent = String(payload.meta.lights_count);
      pointsCountEl.textContent = String(result.points.length);
      resultJsonEl.textContent = JSON.stringify(result, null, 2);
      renderPoints(result);
      summaryCards.forEach(flashElement);
      flashElement(tableWrap);
      flashElement(detailsPanel);
      setStatus("Расчёт обновлён.", "success");
    }}

    async function recomputeNow() {{
      const requestId = ++activeRequestId;
      setStatus("Пересчёт...", "waiting");
      try {{
        const response = await fetch("/api/compute", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ scene_text: buildSceneText() }})
        }});
        const payload = await response.json();
        if (!response.ok) {{
          throw new Error(payload.error || "Неизвестная ошибка");
        }}
        if (requestId !== activeRequestId) {{
          return;
        }}
        renderResult(payload);
      }} catch (error) {{
        if (requestId !== activeRequestId) {{
          return;
        }}
        lastResult = null;
        normalEl.textContent = "-";
        lightsCountEl.textContent = "-";
        pointsCountEl.textContent = "-";
        pointsBody.innerHTML = "";
        detailsPanel.textContent = "Исправьте входной JSON. После этого пересчёт снова заработает.";
        resultJsonEl.textContent = "{{}}";
        setStatus(error.message, "error");
      }}
    }}

    function scheduleRecompute() {{
      clearTimeout(debounceTimer);
      setStatus("Изменения обнаружены. Жду паузу перед пересчётом...", "dirty");
      debounceTimer = setTimeout(recomputeNow, 350);
    }}

    function download(filename, content, mimeType) {{
      const blob = new Blob([content], {{ type: mimeType }});
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    }}

    function buildCsv(result) {{
      if (!result || !result.points.length) {{
        return "";
      }}
      const lightNames = result.points[0].lights.map(light => light.name);
      const header = ["point_id", "x_local", "y_local", "Px", "Py", "Pz", "Lr", "Lg", "Lb"];
      for (const name of lightNames) {{
        header.push(`E_${{name}}_r`, `E_${{name}}_g`, `E_${{name}}_b`);
      }}
      const rows = [header.join(",")];
      for (const point of result.points) {{
        const row = [
          point.point_id,
          ...point.local_point,
          ...point.global_point,
          ...point.L
        ];
        for (const light of point.lights) {{
          row.push(...light.E);
        }}
        rows.push(row.join(","));
      }}
      return rows.join("\\n");
    }}

    tabButtons.forEach(button => {{
      button.addEventListener("click", () => {{
        animateButton(button);
        const targetId = button.dataset.tab;
        tabButtons.forEach(tab => tab.classList.toggle("active", tab === button));
        tabPanels.forEach(panel => panel.classList.toggle("active", panel.id === targetId));
      }});
    }});

    buttons.forEach(button => {{
      button.addEventListener("click", () => animateButton(button));
    }});

    document.getElementById("recompute-btn").addEventListener("click", recomputeNow);
    document.getElementById("sample-btn").addEventListener("click", () => {{
      sceneState = cloneScene(JSON.parse(initialSceneText));
      buildForm();
      scheduleRecompute();
    }});
    document.getElementById("download-json-btn").addEventListener("click", () => {{
      if (!lastResult) {{
        setStatus("Нет корректного результата для экспорта JSON.", "error");
        return;
      }}
      download("scene_output.json", JSON.stringify(lastResult, null, 2), "application/json");
      setStatus("JSON результата скачан.", "success");
    }});
    document.getElementById("download-csv-btn").addEventListener("click", () => {{
      if (!lastResult) {{
        setStatus("Нет корректного результата для экспорта CSV.", "error");
        return;
      }}
      download("scene_output_report.csv", buildCsv(lastResult), "text/csv");
      setStatus("CSV отчёт скачан.", "success");
    }});

    buildForm();
    recomputeNow();
  </script>
</body>
</html>
"""


def _compute_payload(scene_text: str) -> dict[str, Any]:
    scene_input = load_input_data_from_json_text(scene_text)
    scene_result = solve_scene(scene_input)
    return {
        "result": scene_result_to_dict(scene_result),
        "meta": {
            "lights_count": len(scene_input.lights),
            "points_count": len(scene_input.points_local),
        },
    }


class _LightingWebHandler(BaseHTTPRequestHandler):
    initial_scene_text: str = "{}"

    def do_GET(self) -> None:  # noqa: N802
        if self.path not in {"/", "/index.html"}:
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        body = _build_html(self.initial_scene_text).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/compute":
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)

        try:
            payload = json.loads(raw_body.decode("utf-8"))
            if not isinstance(payload, dict) or not isinstance(payload.get("scene_text"), str):
                raise ValueError("Request body must contain string field 'scene_text'.")
            response_payload = _compute_payload(payload["scene_text"])
            self._send_json(HTTPStatus.OK, response_payload)
        except Exception as exc:  # noqa: BLE001 - HTTP endpoint should always return JSON.
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def launch_web_ui(
    initial_input_path: Path | None = None,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> None:
    """Run local web UI for live recomputation."""

    try:
        initial_scene_text = _load_initial_scene_text(initial_input_path)
        if initial_input_path is not None:
            load_input_data(initial_input_path)
    except Exception as exc:  # noqa: BLE001 - launcher should fail early with readable message.
        raise ValueError(f"Cannot load initial input: {exc}") from exc

    handler_cls = type(
        "LightingWebHandler",
        (_LightingWebHandler,),
        {"initial_scene_text": initial_scene_text},
    )

    with ThreadingHTTPServer((host, port), handler_cls) as server:
        print("Local web UI is running.")
        print(f"Open in browser: http://{host}:{port}")
        print("Press Ctrl+C to stop the server.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nWeb UI stopped.")
