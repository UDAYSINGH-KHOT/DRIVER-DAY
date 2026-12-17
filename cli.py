"""Command line: python cli.py {analyze,plan,leave} --help"""
import argparse
from datetime import date, timedelta

from planner.data import load, worked
from planner.model import EarningsModel, backtest
from planner.schedule import best_window, forecast, review_leave


def main():
    ap = argparse.ArgumentParser(description="Driver leave and service planner")
    ap.add_argument("--data", default="data/data.csv")
    ap.add_argument("--decimal-hours", action="store_true", help="online_hours is decimal, not H.MM")
    ap.add_argument("--driver")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("analyze")
    p = sub.add_parser("plan")
    p.add_argument("--start", default=str(date.today() + timedelta(days=1)))
    p.add_argument("--horizon", type=int, default=14)
    p.add_argument("--length", type=int, default=1, help="days needed (2+ for major repair)")
    p.add_argument("--avoid", nargs="*", default=[], help="YYYY-MM-DD")
    lv = sub.add_parser("leave")
    lv.add_argument("date", help="YYYY-MM-DD")
    lv.add_argument("--approved", nargs="*", default=[], help="driver:YYYY-MM-DD")
    lv.add_argument("--max-off", type=int, default=1)
    lv.add_argument("--avoid", nargs="*", default=[])
    a = ap.parse_args()

    df = load(a.data, hmm=not a.decimal_hours)
    model = EarningsModel().fit(df)
    driver = a.driver or model.rate.index[0]

    if a.cmd == "analyze":
        w = worked(df)
        print(f"Rows: {len(df)}  worked: {len(w)}  days off: {len(df) - len(w)}")
        print(f"Correlation of hours with earnings: {w['hours'].corr(w['gross_earnings']):.2f}\n")
        print(model.weekday_table(driver)[["day", "per_hour", "expected", "low", "high", "samples", "confidence"]]
              .round(0).to_string(index=False))
        bt = backtest(df)
        if bt["tested"]:
            print(f"\nBacktest on {bt['tested']} days (error in Rs/hour): "
                  f"model {bt['model_mae']:.1f}, flat average {bt['baseline_mae']:.1f}")
            if bt["tested"] < 20 or not bt["beats_baseline"]:
                print("Small sample: weekday differences are not proven yet. Treat picks as hints.")
    elif a.cmd == "plan":
        table = forecast(model, a.start, a.horizon, driver, a.avoid)
        print(f"Best {a.length}-day slot(s) from {a.start}:")
        for o in best_window(table, a.length):
            print(f"  {o['start']:%d %b} to {o['end']:%d %b} ({o['days']}): about Rs {o['loss']:,.0f} forgone")
    else:
        approved = [tuple(x.split(":", 1)) for x in a.approved]
        r = review_leave(model, driver, a.date, approved, a.max_off, avoid=a.avoid)
        print("APPROVE" if r["approve"] else "DO NOT APPROVE: " + ", ".join(r["reasons"]))
        print(f"Expected earnings that day: Rs {r['expected_loss']:,.0f} (average day Rs {r['average_day']:,.0f})")
        if r["alternative"] is not None:
            print(f"Suggested instead: {r['alternative']:%a %d %b}")


if __name__ == "__main__":
    main()
