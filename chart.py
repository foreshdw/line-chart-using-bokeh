import re
import pandas as pd
from bokeh.plotting import figure, output_file, save, show
from bokeh.models import (
    ColumnDataSource,
    DatetimeTickFormatter,
    HoverTool,
    NumeralTickFormatter,
    Range1d
)

# Baca file txt 
file_path = "soal_chart_bokeh.txt"
with open(file_path, "r") as f:
    raw = f.read()

# Timestamp & Speed
pattern = re.compile(
    r"Timestamp:\s*(?P<ts>[\d\-:\s]+)\n(?:.*\n)*?"
    r"\[\s*\d+\].*?0\.00-10\.00\s+sec\s+.*?\s(?P<rate>[\d\.]+)\s"
    r"(?P<unit>Mbits/sec|Kbits/sec|bits/sec)\s+.*?sender",
    re.MULTILINE,
)

rows = []
for m in pattern.finditer(raw):
    ts = pd.to_datetime(m.group("ts").strip())
    rate = float(m.group("rate"))
    unit = m.group("unit")

    # Normalisasi ke Mbps
    if unit == "Mbits/sec":
        mbps = rate
    elif unit == "Kbits/sec":
        mbps = rate / 1000.0
    else:  # bits/sec
        mbps = rate / 1_000_000.0

    rows.append((ts, mbps))

# Masukkan ke DataFrame
df = pd.DataFrame(rows, columns=["timestamp", "mbps"]).sort_values("timestamp")

# Resample per jam (1 data per jam)
df["hour"] = df["timestamp"].dt.floor("H")
hourly = df.groupby("hour", as_index=False)["mbps"].mean()
hourly["mbps"] = hourly["mbps"].round(2)

# Bokeh Figure
source = ColumnDataSource(hourly.rename(columns={"hour": "x", "mbps": "y"}))

p = figure(
    x_axis_type="datetime",
    width=1200,
    height=500,
    title="Testing Jaringan",
    tools="pan,wheel_zoom,box_zoom,reset,save",
)

p.line(x="x", y="y", source=source, line_width=2, color="blue")

# Label
p.xaxis.axis_label = "DATE TIME"
p.yaxis.axis_label = "Speed (Mbps)"

p.xaxis.formatter = DatetimeTickFormatter(
    hours=["\n%m/%d/%Y\n%H:%M:%S"],
    days=["\n%m/%d/%Y\n%H:%M:%S"],
    months=["\n%m/%d/%Y\n%H:%M:%S"],
    years=["\n%m/%d/%Y\n%H:%M:%S"],
)
p.xaxis.major_label_orientation = 0

# Y-axis
p.yaxis.formatter = NumeralTickFormatter(format="0.00")
p.y_range = Range1d(start=0, end=max(125, hourly["mbps"].max() * 1.1))

# Hover
hover = HoverTool(
    tooltips=[("DATE TIME", "@x{%m/%d/%Y %H:%M:%S}"), ("Speed (Mbps)", "@y{0.00}")],
    formatters={"@x": "datetime"},
    mode="vline",
)
p.add_tools(hover)

output_file("line_chart.html", title="Testing Jaringan - Bokeh")
save(p)
show(p)