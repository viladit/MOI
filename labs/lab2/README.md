# ЛР 2. Расчет интеграла методом Монте-Карло

Лабораторная работа посвящена вычислению интеграла функции `f(x) = x^2` на интервале `[2, 5]`.

## Реализованные методы

- аналитическое вычисление;
- простой Monte Carlo по равномерной выборке;
- stratified Monte Carlo со шагами `1` и `0.5`;
- importance sampling для плотностей `p(x) ~ x`, `p(x) ~ x^2`, `p(x) ~ x^3`;
- multiple importance sampling для плотностей `p1(x) ~ x` и `p2(x) ~ x^3`;
- Russian roulette с вероятностями выживания `0.5`, `0.75`, `0.95`.

## Краткие пояснения

- Для importance sampling плотности нормируются на `[2, 5]` аналитически.
- Сэмплирование для `x^k` выполняется через inverse transform sampling.
- MIS реализует две эвристики:
  - `balance`: `w1 = p1 / (p1 + p2)`, `w2 = p2 / (p1 + p2)`;
  - `power`: `w1 = p1^2 / (p1^2 + p2^2)`, `w2 = p2^2 / (p1^2 + p2^2)`.
- В Russian roulette каждая базовая Monte Carlo-вкладка выживает с вероятностью `q`; после выживания вклад делится на `q`, поэтому математическое ожидание не меняется.

## Команды запуска

```bash
python app.py lab2 --input labs/lab2/examples/sample_config.json --output labs/lab2/examples/sample_results.json --csv labs/lab2/examples/sample_results.csv --seed 42
python app.py lab2 --table --seed 42
```

## Выходные данные

- JSON: полный отчёт со всеми методами и конфигурацией;
- CSV: плоская таблица с полями
  `method`, `variant`, `N`, `estimated_integral`, `true_integral`, `abs_error`, `estimated_error`.

## Ограничения и допущения

- Используется стандартный генератор псевдослучайных чисел `random.Random`.
- `estimated_error` рассчитывается по условию задачи как `I_true / sqrt(N)`.
- Аналитическая строка в итоговой таблице сохраняется с `N = 0`, чтобы истинное значение было видно рядом с численными методами.

