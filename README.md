# Лабораторные работы по курсу «Методы обработки изображений»

Проект объединяет несколько лабораторных работ в одном Python-репозитории и одном PyCharm project.

Сейчас в проекте есть:

- ЛР 1. Вычисление яркости в точках на поверхности.
- ЛР 2. Расчет интеграла функции на заданном промежутке методом Монте-Карло.

Для ЛР 1 кроме CLI есть два интерактивных режима:

- desktop-GUI на `tkinter`;
- локальный web-интерфейс в браузере, который особенно удобен как fallback, если в системе нет `tkinter`.

## Запуск ЛР 1

Совместимый старый запуск сохранён:

```bash
python app.py --input labs/lab1/examples/sample_input.json --output labs/lab1/examples/sample_output.json
```

Также можно запускать явно как подкоманду:

```bash
python app.py lab1 --input labs/lab1/examples/sample_input.json --output labs/lab1/examples/sample_output.json
python app.py lab1 --gui --input labs/lab1/examples/sample_input.json
python app.py lab1 --web --input labs/lab1/examples/sample_input.json
```

## Запуск ЛР 2

```bash
python app.py lab2 --input labs/lab2/examples/sample_config.json --output labs/lab2/examples/sample_results.json --csv labs/lab2/examples/sample_results.csv --seed 42
python app.py lab2 --table --seed 42
```

Отдельное описание ЛР 2 находится в [labs/lab2/README.md](/Users/viladit/PycharmProjects/MOI/labs/lab2/README.md).

## ЛР 1. Формулы и реализация

Обозначения в коде повторяют постановку задачи.

1. Сила излучения источника:

\[
I(\mathrm{RGB}, \vec{s}) = I_0(\mathrm{RGB}) \cdot \max(0, \cos\theta)
\]

2. Освещённость точки:

\[
E(\mathrm{RGB}, \vec{P_T}) = I(\mathrm{RGB}, \vec{s}) \cdot \frac{\max(0, \cos\alpha)}{R^2}
\]

3. Переход из локальных координат в глобальные:

\[
\vec{P_T} = \vec{P_0} +
\frac{\vec{P_1}-\vec{P_0}}{\|\vec{P_1}-\vec{P_0}\|} \cdot x +
\frac{\vec{P_2}-\vec{P_0}}{\|\vec{P_2}-\vec{P_0}\|} \cdot y
\]

4. Нормаль треугольника:

\[
\vec{N} =
\frac{(\vec{P_2}-\vec{P_0}) \times (\vec{P_1}-\vec{P_0})}
{\|(\vec{P_1}-\vec{P_0}) \times (\vec{P_2}-\vec{P_0})\|}
\]

5. Вспомогательные величины:

\[
\vec{s} = \vec{P_T} - \vec{P_L}, \quad
R^2 = \|\vec{s}\|^2, \quad
\cos\alpha = \frac{\vec{s}\cdot\vec{N}}{\|\vec{s}\|}, \quad
\cos\theta = \frac{\vec{s}\cdot\vec{O}}{\|\vec{s}\|}
\]

6. Яркость:

\[
L(\mathrm{RGB}, \vec{P_T}, \vec{v}) =
\frac{1}{\pi}\sum_i
\left[E_i(\mathrm{RGB}, \vec{P_T}) \cdot f_i(\mathrm{RGB}, \vec{P_T}, \vec{v}, \vec{s_i})\right]
\]

7. BRDF:

\[
f(\mathrm{RGB}, \vec{P_T}, \vec{v}, \vec{s}) =
K(\mathrm{RGB}) \cdot \left(k_d + k_s \cdot \max(0, \vec{h}\cdot\vec{N})^{k_e}\right)
\]

8. Полувектор:

\[
\vec{h} = \frac{\vec{v} + \vec{s}}{\|\vec{v} + \vec{s}\|}
\]

## Важные замечания по реализации

- Нормаль вычисляется строго по формуле из задания. Поэтому её направление зависит от порядка вершин.
- Направления `O` и `V` нормируются при чтении JSON.
- Если `R^2` почти нулевое, вклад источника полагается нулевым, чтобы избежать деления на ноль.
- Если `h = v + s` почти нулевой, зеркальная часть BRDF полагается нулевой, а диффузная остаётся.
- Отрицательные `kd`, `ks`, `ke` не запрещаются автоматически. Они участвуют в вычислениях как есть.
- Особый случай `max(0, h·N) = 0` и `ke < 0` математически сингулярен. В проекте зеркальный вклад для него принудительно берётся равным `0`, и это сделано намеренно для устойчивости вычислений.
- RGB-компоненты `I0` и `K` проверяются как неотрицательные конечные числа.

## Структура проекта

```text
project/
  README.md
  requirements.txt
  pyproject.toml
  app.py
  common/
    __init__.py
    random_utils.py
    math_utils.py
    io_utils.py
  labs/
    __init__.py
    lab1/
      __init__.py
      geometry.py
      lighting.py
      brdf.py
      models.py
      io_utils.py
      solver.py
      gui.py
      web_ui.py
      examples/
        sample_input.json
        sample_output.json
        sample_output_report.csv
      tests/
        test_geometry.py
        test_lighting.py
        test_solver.py
    lab2/
      __init__.py
      README.md
      analytic.py
      monte_carlo_basic.py
      monte_carlo_stratified.py
      monte_carlo_importance.py
      monte_carlo_multiple_importance.py
      monte_carlo_russian_roulette.py
      models.py
      solver.py
      report_utils.py
      cli.py
      examples/
        sample_config.json
        sample_results.json
        sample_results.csv
      tests/
        test_analytic.py
        test_basic.py
        test_stratified.py
        test_importance.py
        test_multiple_importance.py
        test_russian_roulette.py
        test_cli.py
  reports/
    lab1/
      report.tex
      report.pdf
    lab2/
      report.tex
      report.pdf
```

## Установка

Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Если `pytest` уже установлен, дополнительных зависимостей не нужно.

## Запуск программы

```bash
python app.py --input labs/lab1/examples/sample_input.json --output labs/lab1/examples/sample_output.json
```

Дополнительный CSV-отчёт:

```bash
python app.py --input labs/lab1/examples/sample_input.json --output labs/lab1/examples/sample_output.json --report-table
```

В этом режиме рядом с JSON будет создан файл `sample_output_report.csv`.

## Интерактивный интерфейс

При необходимости можно запустить GUI с живым пересчётом:

```bash
python app.py --gui
```

Или сразу открыть конкретный входной файл:

```bash
python app.py --gui --input labs/lab1/examples/sample_input.json
```

Что умеет интерфейс:

- открывать и редактировать входной JSON;
- автоматически пересчитывать сцену после каждого изменения;
- показывать нормаль, список точек и итоговые `L(RGB)`;
- показывать подробные промежуточные величины по выбранной точке и каждому источнику;
- экспортировать текущий результат в JSON и CSV.

## Web-интерфейс

Если `tkinter` в системе недоступен, используйте браузерный режим:

```bash
python app.py --web
```

Или с конкретным входным файлом:

```bash
python app.py --web --input labs/lab1/examples/sample_input.json
```

После запуска приложение выведет локальный адрес вида [http://127.0.0.1:8000](http://127.0.0.1:8000), который нужно открыть в браузере.

Особенности web-режима:

- работает без `tkinter`;
- автоматически пересчитывает сцену после редактирования JSON;
- показывает таблицу точек и подробности по выбранной точке;
- позволяет скачать результат как JSON и CSV прямо из браузера.

## Запуск тестов

```bash
pytest -q
```

Pytest настроен так, чтобы запускать тесты и для ЛР 1, и для ЛР 2 одной командой.

## Пример входного JSON

См. файл [sample_input.json](/Users/viladit/PycharmProjects/MOI/labs/lab1/examples/sample_input.json).

## Пример выходного JSON

После запуска создаётся файл [sample_output.json](/Users/viladit/PycharmProjects/MOI/labs/lab1/examples/sample_output.json) со структурой:

```json
{
  "normal": [0.0, 0.0, -1.0],
  "points": [
    {
      "point_id": 0,
      "local_point": [0.0, 0.0],
      "global_point": [0.0, 0.0, 0.0],
      "lights": [
        {
          "name": "L1",
          "s": [-2.0, -2.0, -5.0],
          "R2": 33.0,
          "cos_alpha": 0.8703882797784892,
          "cos_theta": 0.8703882797784892,
          "I": [174.07765595569785, 156.66989036012805, 139.26212476455828],
          "E": [4.591368227731865, 4.132231404958677, 3.6730945821854917]
        }
      ],
      "L": [1.6535951098385615, 1.250813266636466, 1.0035536202050115]
    }
  ]
}
```

Фактический файл содержит более подробные промежуточные величины по каждому источнику.

## Физический смысл величин

- `I0(RGB)`: сила излучения источника вдоль его оси.
- `O`: ось источника, задающая направленность излучения.
- `E(RGB)`: освещённость точки на поверхности.
- `K(RGB)`: цвет поверхности.
- `kd`: вклад диффузного отражения.
- `ks`: вклад зеркального отражения.
- `ke`: показатель степени, управляющий шириной блика.
- `L(RGB)`: итоговая яркость точки в направлении наблюдения.

## Ключевые модули

- [app.py](/Users/viladit/PycharmProjects/MOI/app.py): CLI-приложение.
- [geometry.py](/Users/viladit/PycharmProjects/MOI/labs/lab1/geometry.py): геометрия и нормировка.
- [lighting.py](/Users/viladit/PycharmProjects/MOI/labs/lab1/lighting.py): освещённость от источников.
- [brdf.py](/Users/viladit/PycharmProjects/MOI/labs/lab1/brdf.py): BRDF и полувектор.
- [solver.py](/Users/viladit/PycharmProjects/MOI/labs/lab1/solver.py): итоговый расчёт по всем точкам.
