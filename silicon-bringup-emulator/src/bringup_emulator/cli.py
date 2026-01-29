from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from bringup_emulator.platform import PlatformConfig, Platform
from bringup_emulator.bringup_fsm import BringUpFSM

app = typer.Typer(add_completion=False)
console = Console()


@app.callback()
def main_callback():
    """Silicon bring-up emulator CLI."""
    pass


@app.command()
def run(out: Path = typer.Option(Path("out"), help="Output directory for logs and artifacts")):
    """Run bring-up sequence and write timeline + logs."""
    cfg = PlatformConfig()
    plat = Platform(cfg)
    fsm = BringUpFSM(plat, out)

    ok, results = fsm.run()

    t = Table(title="Bring-Up Stage Results")
    t.add_column("stage")
    t.add_column("ok")
    t.add_column("duration_ms")
    for r in results:
        t.add_row(r.stage, str(r.ok), str(r.duration_ms))
    console.print(t)

    console.print(f"\nArtifacts:")
    console.print(f" - {out / 'bringup_logs.jsonl'}")
    console.print(f" - {out / 'bringup_timeline.json'}")
    console.print(f"\nResult: {'PASS' if ok else 'FAIL'}")


# ✅ VALIDATE COMMAND MUST BE HERE (BEFORE main)
@app.command()
def validate(
    plan: Path = typer.Option(Path("data/demo/testplan.yaml"), help="Path to testplan.yaml"),
    out: Path = typer.Option(Path("out"), help="Output directory"),
):
    from bringup_emulator.testplan import load_testplan
    from bringup_emulator.testsuite import ValidationRunner

    tp = load_testplan(plan)
    vr = ValidationRunner(tp, out)
    df = vr.run()
    from bringup_emulator.report import generate_report
    generate_report(out, vr.platform.regs.dump())

    console.print(df)

    console.print(f"\nArtifacts:")
    console.print(f" - {out / 'validation_matrix.csv'}")
    console.print(f" - {out / 'failures.jsonl'}")


def main():
    app()


if __name__ == "__main__":
    main()
