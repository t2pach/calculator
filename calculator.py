#!/usr/bin/env python3
"""Сайт-калькулятор: сложение, вычитание, умножение и деление двух чисел."""

import os
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs


HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", "8765"))


def fmt(value):
    if value == int(value):
        return str(int(value))
    return f"{value:.6g}"


def calculate(raw_a, raw_b):
    try:
        a = float(raw_a.replace(",", "."))
        b = float(raw_b.replace(",", "."))
    except ValueError:
        return None, "Введите два числа."

    division = "делить на ноль нельзя" if b == 0 else fmt(a / b)
    return {
        "a": fmt(a),
        "b": fmt(b),
        "rows": [
            ("Сложение", f"{fmt(a)} + {fmt(b)}", fmt(a + b)),
            ("Вычитание", f"{fmt(a)} − {fmt(b)}", fmt(a - b)),
            ("Умножение", f"{fmt(a)} × {fmt(b)}", fmt(a * b)),
            ("Деление", f"{fmt(a)} ÷ {fmt(b)}", division),
        ],
    }, ""


def page(a="", b="", result=None, error=""):
    error_block = f"<p class='error' role='alert'>{escape(error)}</p>" if error else ""
    if result:
        cards = "".join(
            f"""<article class="op">
              <h3>{escape(title)}</h3>
              <p class="expr">{escape(expr)}</p>
              <p class="value">{escape(value)}</p>
            </article>"""
            for title, expr, value in result["rows"]
        )
        result_block = f"""
        <section class="results" id="result">
          <div class="results-head">
            <h2>Результат для {escape(result["a"])} и {escape(result["b"])}</h2>
            <p>Поля для ввода уже пустые. Введите новую пару и снова нажмите «Отправить».</p>
          </div>
          <div class="ops">{cards}</div>
        </section>"""
    else:
        result_block = ""

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Счёт — калькулятор двух чисел</title>
  <style>
    :root {{
      --ink: #1c1915;
      --muted: #5e564c;
      --paper: #f6f1e7;
      --card: #fffdf8;
      --line: #e4d9c8;
      --accent: #b8431f;
      --accent-dark: #8d3014;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at top left, #fff 0, transparent 28rem),
        var(--paper);
      font-family: "Iowan Old Style", Palatino, "Palatino Linotype", Georgia, serif;
      line-height: 1.45;
    }}
    a {{ color: inherit; }}
    .wrap {{
      width: min(68rem, calc(100% - 2rem));
      margin: 0 auto;
    }}
    header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      padding: 1.25rem 0;
    }}
    .brand {{
      font-weight: 700;
      letter-spacing: 0.04em;
      text-decoration: none;
      text-transform: uppercase;
    }}
    nav {{ display: flex; gap: 1.1rem; }}
    nav a {{ color: var(--muted); text-decoration: none; }}
    nav a:hover {{ color: var(--ink); }}
    .hero {{
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 2rem;
      align-items: start;
      padding: 1rem 0 3rem;
    }}
    h1 {{
      margin: 0 0 0.6rem;
      font-size: clamp(2.4rem, 5vw, 4.2rem);
      line-height: 0.95;
      font-weight: 700;
    }}
    .lead {{
      max-width: 34rem;
      margin: 0;
      color: var(--muted);
      font-size: 1.15rem;
    }}
    form, .panel {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 1.25rem;
    }}
    form h2, .about h2, .results h2 {{ margin: 0 0 0.8rem; font-size: 1.35rem; }}
    label {{ display: block; margin-bottom: 0.85rem; font-size: 0.95rem; }}
    input {{
      display: block;
      width: 100%;
      margin-top: 0.3rem;
      padding: 0.7rem 0.8rem;
      border: 1px solid var(--line);
      border-radius: 10px;
      background: #fff;
      font: inherit;
      font-size: 1.05rem;
    }}
    button {{
      width: 100%;
      margin-top: 0.2rem;
      padding: 0.75rem 1rem;
      border: 0;
      border-radius: 10px;
      background: var(--accent);
      color: #fffaf6;
      font: inherit;
      font-size: 1.05rem;
      cursor: pointer;
    }}
    button:hover {{ background: var(--accent-dark); }}
    .error {{ margin: 0 0 0.8rem; color: var(--accent-dark); }}
    .results {{ padding-bottom: 1rem; }}
    .results-head p, .about p {{ margin: 0; color: var(--muted); }}
    .ops {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 0.8rem;
      margin-top: 1rem;
    }}
    .op {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 1rem;
    }}
    .op h3 {{ margin: 0; font-size: 0.95rem; color: var(--muted); font-weight: 600; }}
    .expr {{ margin: 0.45rem 0 0.2rem; }}
    .value {{ margin: 0; font-size: 1.7rem; }}
    .about {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 1.5rem;
      padding: 0 0 3rem;
    }}
    footer {{
      border-top: 1px solid var(--line);
      padding: 1rem 0 1.5rem;
      color: var(--muted);
    }}
    @media (max-width: 800px) {{
      .hero, .about, .ops {{ grid-template-columns: 1fr; }}
      header {{ align-items: flex-start; flex-direction: column; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <a class="brand" href="/">Счёт</a>
      <nav>
        <a href="#calc">Калькулятор</a>
        <a href="#about">Как считается</a>
      </nav>
    </header>
    <section class="hero" id="calc">
      <div>
        <h1>Два числа, четыре действия</h1>
        <p class="lead">Введите пару чисел и отправьте форму. Сайт посчитает сумму, разность, произведение и частное, затем снова попросит новые числа.</p>
      </div>
      <form method="post" action="/#result">
        <h2>Новые числа</h2>
        {error_block}
        <label>Первое число
          <input type="text" name="a" inputmode="decimal" required value="{escape(a)}" autocomplete="off">
        </label>
        <label>Второе число
          <input type="text" name="b" inputmode="decimal" required value="{escape(b)}" autocomplete="off">
        </label>
        <button type="submit">Отправить</button>
      </form>
    </section>
    {result_block}
    <section class="about" id="about">
      <div>
        <h2>Как считается</h2>
        <p>Сложение и умножение идут в обычном порядке. Вычитание — первое минус второе. Деление — первое на второе. Ноль во втором поле останавливает только деление.</p>
      </div>
      <div class="panel">
        <p>После ответа поля очищаются. Можно сразу ввести следующую пару, не обновляя страницу вручную.</p>
      </div>
    </section>
    <footer>Калькулятор двух чисел</footer>
  </div>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(page())

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = parse_qs(self.rfile.read(length).decode("utf-8"))
        raw_a = data.get("a", [""])[0].strip()
        raw_b = data.get("b", [""])[0].strip()
        result, error = calculate(raw_a, raw_b)
        if error:
            self._send(page(raw_a, raw_b, error=error))
            return
        self._send(page(result=result))

    def _send(self, html):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Сайт: http://{HOST}:{PORT}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
