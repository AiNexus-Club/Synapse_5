# Network Watch

Read [START-HERE.md](START-HERE.md) for a five-minute shift walkthrough and
[PS.md](PS.md) for the challenge.

I made this for the next shift at the campus network desk. It reads a flow
export, calls out unusual port activity and large outbound flows, and puts
the evidence in a page the shift can open.

Run with Python 3.10 or newer:

```sh
python watch.py
```

Open `out/network.html` for the full list. Pass another CSV as the first
argument and use `--output` to choose the report location. Use `--help`
for terminal options. The supplied flow records are simulated.

See [desk notes](data/desk-notes.txt) for the campus layout and scheduled
work, and [DEVLOG.md](DEVLOG.md) for where I left it.
