"""Dump raw daily price history (stocks, NIFTY, ETFs, macro) to state/data/prices/ as CSV,
so strategy research can run offline on exactly the data the bot sees.

    python -m bot.lab export
"""
import pandas as pd

from . import config

OUT = config.STATE_DIR / "data" / "prices"

# Cheap, liquid NSE ETFs a ₹10,000 account can actually buy in whole units
ETFS = ["NIFTYBEES", "JUNIORBEES", "BANKBEES", "GOLDBEES", "SILVERBEES", "LIQUIDBEES", "LIQUIDCASE",
        "MON100", "MAFANG", "MOM30IETF", "MOMOMENTUM", "LOWVOLIETF", "ALPL30IETF", "NV20IETF",
        "QUAL30IETF", "MIDCAPETF", "MID150BEES", "ITBEES", "PSUBNKBEES", "CPSEETF", "HDFCSML250",
        "GILT5YBEES", "LTGILTBEES", "SETFNIF50", "ICICIB22", "PHARMABEES", "AUTOBEES", "INFRABEES"]
INDICES = ["^NSEI", "^NSEBANK", "^CNXIT", "^NSMIDCP", "^CRSLDX", "^INDIAVIX"]


def _dl(tickers, period):
    import yfinance as yf
    raw = yf.download(tickers, period=period, interval="1d", auto_adjust=True, progress=False,
                      group_by="column", threads=True)
    c, v = raw["Close"].copy(), raw["Volume"].copy()
    for df in (c, v):
        df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
        df.columns = [x.replace(".NS", "") for x in df.columns]
    keep = [x for x in c.columns if c[x].notna().sum() > 100]
    print(f"[export] {len(keep)}/{len(tickers)} ok; missing: {sorted(set(c.columns) - set(keep))}")
    return c[keep], v.reindex(columns=keep)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    c, v = _dl([f"{t}.NS" for t in config.UNIVERSE], f"{config.HISTORY_YEARS}y")
    c.round(3).to_csv(OUT / "stocks_close.csv")
    v.to_csv(OUT / "stocks_volume.csv")
    c, v = _dl([f"{t}.NS" for t in ETFS] + INDICES, "15y")
    c.round(3).to_csv(OUT / "etf_index_close.csv")
    v.to_csv(OUT / "etf_index_volume.csv")
    c, _ = _dl(list(config.MACRO.values()), "15y")
    c.round(4).to_csv(OUT / "macro_close.csv")
    print("[export] done:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
