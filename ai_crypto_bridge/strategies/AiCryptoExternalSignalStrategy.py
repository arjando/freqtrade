from __future__ import annotations

import json
import os
from datetime import timedelta
from pathlib import Path
from typing import Any

import pandas as pd
from pandas import DataFrame

from freqtrade.persistence import Trade
from freqtrade.strategy import IStrategy


class AiCryptoExternalSignalStrategy(IStrategy):
    INTERFACE_VERSION = 3

    timeframe = "15m"
    can_short = True
    process_only_new_candles = True
    startup_candle_count = 1

    minimal_roi = {"0": 100}
    stoploss = -0.99
    use_exit_signal = True
    ignore_roi_if_entry_signal = False

    signal_valid_minutes = 20
    max_scanner_leverage = 10.0

    def bot_start(self, **kwargs) -> None:
        self._signals = self._load_signals()

    def bot_loop_start(self, current_time, **kwargs) -> None:
        self._signals = self._load_signals()

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["enter_long"] = 0
        dataframe["enter_short"] = 0
        dataframe["enter_tag"] = ""
        if dataframe.empty:
            return dataframe

        pair = metadata.get("pair", "")
        signals = [signal for signal in self._signals if self._pair_matches(signal, pair)]
        if not signals:
            return dataframe

        dates = pd.to_datetime(dataframe["date"], utc=True)
        for signal in signals:
            entry_time = pd.to_datetime(signal.get("entry_time"), utc=True, errors="coerce")
            if pd.isna(entry_time):
                continue
            valid_until = entry_time + timedelta(minutes=self.signal_valid_minutes)
            mask = (dates >= entry_time) & (dates <= valid_until)
            tag = str(signal.get("signal_id", ""))[:64]
            if signal.get("side") == "long":
                dataframe.loc[mask, "enter_long"] = 1
                dataframe.loc[mask, "enter_tag"] = tag
            elif signal.get("side") == "short":
                dataframe.loc[mask, "enter_short"] = 1
                dataframe.loc[mask, "enter_tag"] = tag
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["exit_long"] = 0
        dataframe["exit_short"] = 0
        return dataframe

    def custom_stake_amount(
        self,
        pair: str,
        current_time,
        current_rate: float,
        proposed_stake: float,
        min_stake: float | None,
        max_stake: float,
        leverage: float,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> float | None:
        signal = self._signal_for_entry(pair, current_time, side, entry_tag)
        if not signal:
            return None
        stake = self._float(signal.get("margin_required"), proposed_stake)
        return max(min(stake, max_stake), min_stake or 0.0)

    def leverage(
        self,
        pair: str,
        current_time,
        current_rate: float,
        proposed_leverage: float,
        max_leverage: float,
        entry_tag: str | None,
        side: str,
        **kwargs,
    ) -> float:
        signal = self._signal_for_entry(pair, current_time, side, entry_tag)
        if not signal:
            return min(proposed_leverage, self.max_scanner_leverage, max_leverage)
        scanner_leverage = self._float(signal.get("leverage"), proposed_leverage)
        return max(1.0, min(scanner_leverage, self.max_scanner_leverage, max_leverage))

    def custom_exit(
        self,
        pair: str,
        trade: Trade,
        current_time,
        current_rate: float,
        current_profit: float,
        **kwargs,
    ) -> str | bool | None:
        side = "short" if trade.is_short else "long"
        signal = self._signal_for_trade(pair, trade, side)
        if not signal:
            return None
        stoploss = self._float(signal.get("stoploss"), 0.0)
        takeprofit = self._float(signal.get("takeprofit"), 0.0)
        if side == "long":
            if takeprofit and current_rate >= takeprofit:
                return "scanner_takeprofit"
            if stoploss and current_rate <= stoploss:
                return "scanner_stoploss"
        else:
            if takeprofit and current_rate <= takeprofit:
                return "scanner_takeprofit"
            if stoploss and current_rate >= stoploss:
                return "scanner_stoploss"
        return None

    def _load_signals(self) -> list[dict[str, Any]]:
        path = Path(os.environ.get("AI_CRYPTO_SIGNALS_PATH", "execution_signals.jsonl"))
        if not path.exists():
            return []
        signals = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            signal = json.loads(line)
            if self._valid_signal(signal):
                signals.append(signal)
        return signals

    def _valid_signal(self, signal: dict[str, Any]) -> bool:
        return (
            signal.get("schema_version") == "execution_signal.v1"
            and signal.get("dry_run_only") is True
            and signal.get("side") in {"long", "short"}
            and signal.get("signal_status") in {"dry_run_replay", "new"}
        )

    def _signal_for_entry(
        self,
        pair: str,
        current_time,
        side: str,
        entry_tag: str | None,
    ) -> dict[str, Any] | None:
        if entry_tag:
            for signal in self._signals:
                if signal.get("signal_id") == entry_tag:
                    return signal
        current = self._utc_timestamp(current_time)
        candidates = []
        for signal in self._signals:
            if not self._pair_matches(signal, pair) or signal.get("side") != side:
                continue
            entry_time = pd.to_datetime(signal.get("entry_time"), utc=True, errors="coerce")
            if pd.isna(entry_time):
                continue
            age = abs((current - entry_time).total_seconds())
            if age <= self.signal_valid_minutes * 60:
                candidates.append((age, signal))
        if not candidates:
            return None
        return sorted(candidates, key=lambda item: item[0])[0][1]

    def _signal_for_trade(self, pair: str, trade: Trade, side: str) -> dict[str, Any] | None:
        enter_tag = getattr(trade, "enter_tag", "") or ""
        if enter_tag:
            for signal in self._signals:
                if signal.get("signal_id") == enter_tag:
                    return signal
        return self._signal_for_entry(pair, trade.open_date_utc, side, None)

    def _pair_matches(self, signal: dict[str, Any], pair: str) -> bool:
        signal_pair = str(signal.get("freqtrade_pair", ""))
        if signal_pair == pair:
            return True
        if os.environ.get("AI_CRYPTO_KRAKEN_FUTURES_PAIR_MAP", "").lower() not in {"1", "true", "yes"}:
            return False
        return self._kraken_futures_pair(signal_pair) == pair

    @staticmethod
    def _kraken_futures_pair(pair: str) -> str:
        if pair.endswith("/USDT:USDT"):
            return pair.replace("/USDT:USDT", "/USD:USD")
        return pair

    @staticmethod
    def _utc_timestamp(value: Any) -> pd.Timestamp:
        timestamp = pd.Timestamp(value)
        if timestamp.tzinfo is None:
            return timestamp.tz_localize("UTC")
        return timestamp.tz_convert("UTC")

    @staticmethod
    def _float(value: Any, default: float) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return default
