# RefriScan

**Industrial project · Dawlance · April–September 2026**

During my graduate traineeship, I worked on a diagnostic tool for refrigerator testing. RefriScan belongs to Dawlance. Its implementation, technical documentation and operating data remain private.

**[Try the independent clock exercise](https://aamiralimashori.pages.dev/demos/refriscan/)** · [Project overview](https://aamiralimashori.pages.dev/projects/refriscan/)

The examples here use invented readings and timing. They do not reproduce the company’s system.

## Try a read-only example

A separate Python exercise compares a fictional status report with an observation. Python 3.10 or later is enough. It runs locally without any device connection.

```sh
python check_display.py
python check_display.py --max-age 2
python -m unittest -v
python -m doctest -v check_display.py
```

[Sample data](fan_trace.csv) · [All live demos](https://aamiralimashori.pages.dev/demos/) · [My portfolio](https://aamiralimashori.pages.dev/)
