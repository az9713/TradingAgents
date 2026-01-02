"""Backtest Report Generation."""

from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
import json
import csv


class BacktestReporter:
    """Generates backtest reports in various formats."""

    def __init__(self, result: "BacktestResult"):
        """
        Initialize reporter with backtest result.

        Args:
            result: BacktestResult object to report on
        """
        self.result = result

    def to_json(self, filepath: Path = None) -> str:
        """
        Generate JSON report.

        Args:
            filepath: Optional path to save file

        Returns:
            JSON string
        """
        data = self.result.to_dict()

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)

        return json.dumps(data, indent=2, default=str)

    def to_csv(self, output_dir: Path) -> Dict[str, Path]:
        """
        Generate CSV reports (trades, daily values, summary).

        Args:
            output_dir: Directory to save CSV files

        Returns:
            Dictionary of generated file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        files = {}

        # Trades CSV
        trades_file = output_dir / f"{self.result.ticker}_trades.csv"
        self._write_trades_csv(trades_file)
        files["trades"] = trades_file

        # Daily values CSV
        daily_file = output_dir / f"{self.result.ticker}_daily.csv"
        self._write_daily_csv(daily_file)
        files["daily"] = daily_file

        # Summary CSV
        summary_file = output_dir / f"{self.result.ticker}_summary.csv"
        self._write_summary_csv(summary_file)
        files["summary"] = summary_file

        return files

    def _write_trades_csv(self, filepath: Path):
        """Write trades to CSV."""
        if not self.result.trades:
            return

        fieldnames = [
            'date', 'ticker', 'action', 'quantity', 'price',
            'value', 'transaction_cost', 'pnl', 'reasoning'
        ]

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for trade in self.result.trades:
                if hasattr(trade, 'to_dict'):
                    writer.writerow(trade.to_dict())
                else:
                    writer.writerow(trade)

    def _write_daily_csv(self, filepath: Path):
        """Write daily portfolio values to CSV."""
        if not self.result.portfolio_history:
            return

        fieldnames = [
            'date', 'cash', 'positions_value', 'total_value',
            'daily_return', 'cumulative_return'
        ]

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for snapshot in self.result.portfolio_history:
                if hasattr(snapshot, 'to_dict'):
                    writer.writerow(snapshot.to_dict())
                else:
                    writer.writerow(snapshot)

    def _write_summary_csv(self, filepath: Path):
        """Write summary metrics to CSV."""
        metrics = self.result.metrics

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Metric', 'Value'])
            writer.writerow(['Ticker', self.result.ticker])
            writer.writerow(['Start Date', self.result.start_date])
            writer.writerow(['End Date', self.result.end_date])
            writer.writerow(['---', '---'])
            for key, value in metrics.items():
                if isinstance(value, float):
                    writer.writerow([key, f"{value:.4f}"])
                else:
                    writer.writerow([key, value])

    def to_html(self, filepath: Path = None) -> str:
        """
        Generate HTML report.

        Args:
            filepath: Optional path to save file

        Returns:
            HTML string
        """
        metrics = self.result.metrics
        r = self.result

        html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Backtest Report - {r.ticker}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; }}
        h2 {{ color: #666; margin-top: 30px; }}
        .metrics {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin: 20px 0; }}
        .metric {{ background: #f9f9f9; padding: 15px; border-radius: 5px; text-align: center; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #4CAF50; }}
        .metric-label {{ color: #666; font-size: 12px; text-transform: uppercase; }}
        .negative {{ color: #f44336; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #4CAF50; color: white; }}
        tr:hover {{ background: #f5f5f5; }}
        .summary-box {{ background: #e8f5e9; padding: 20px; border-radius: 5px; margin: 20px 0; }}
        .footer {{ text-align: center; color: #999; margin-top: 30px; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Backtest Report: {r.ticker}</h1>
        <p>Period: {r.start_date} to {r.end_date}</p>

        <div class="summary-box">
            <h2>Summary</h2>
            <p>Initial Capital: <strong>${r.initial_capital:,.2f}</strong></p>
            <p>Final Value: <strong>${r.final_value:,.2f}</strong></p>
            <p>Total Return: <strong class="{'negative' if metrics.get('total_return_pct', 0) < 0 else ''}">{metrics.get('total_return_pct', 0):.2f}%</strong></p>
        </div>

        <h2>Performance Metrics</h2>
        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{metrics.get('sharpe_ratio', 0):.2f}</div>
                <div class="metric-label">Sharpe Ratio</div>
            </div>
            <div class="metric">
                <div class="metric-value {'negative' if metrics.get('max_drawdown_pct', 0) > 10 else ''}">{metrics.get('max_drawdown_pct', 0):.2f}%</div>
                <div class="metric-label">Max Drawdown</div>
            </div>
            <div class="metric">
                <div class="metric-value">{metrics.get('win_rate_pct', 0):.1f}%</div>
                <div class="metric-label">Win Rate</div>
            </div>
            <div class="metric">
                <div class="metric-value">{metrics.get('profit_factor', 0):.2f}</div>
                <div class="metric-label">Profit Factor</div>
            </div>
            <div class="metric">
                <div class="metric-value">{metrics.get('sortino_ratio', 0):.2f}</div>
                <div class="metric-label">Sortino Ratio</div>
            </div>
            <div class="metric">
                <div class="metric-value">{metrics.get('num_trades', 0)}</div>
                <div class="metric-label">Total Trades</div>
            </div>
        </div>

        <h2>Trade History</h2>
        <table>
            <tr>
                <th>Date</th>
                <th>Action</th>
                <th>Quantity</th>
                <th>Price</th>
                <th>Value</th>
                <th>P&L</th>
            </tr>
            {''.join(self._trade_row(t) for t in r.trades[:50])}
        </table>
        {f'<p><em>Showing first 50 of {len(r.trades)} trades</em></p>' if len(r.trades) > 50 else ''}

        <div class="footer">
            Generated by TradingAgents Backtesting Engine<br>
            {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>"""

        if filepath:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html)

        return html

    def _trade_row(self, trade) -> str:
        """Generate HTML row for a trade."""
        if hasattr(trade, 'to_dict'):
            t = trade.to_dict()
        else:
            t = trade

        pnl = t.get('pnl', 0)
        pnl_class = 'negative' if pnl < 0 else ''

        return f"""
            <tr>
                <td>{t.get('date', 'N/A')}</td>
                <td>{t.get('action', 'N/A')}</td>
                <td>{t.get('quantity', 0):.2f}</td>
                <td>${t.get('price', 0):.2f}</td>
                <td>${t.get('value', 0):.2f}</td>
                <td class="{pnl_class}">${pnl:.2f}</td>
            </tr>"""

    def print_summary(self):
        """Print summary to console."""
        r = self.result
        m = r.metrics

        print("\n" + "=" * 60)
        print(f"BACKTEST RESULTS: {r.ticker}")
        print("=" * 60)
        print(f"Period: {r.start_date} to {r.end_date}")
        print(f"Initial Capital: ${r.initial_capital:,.2f}")
        print(f"Final Value: ${r.final_value:,.2f}")
        print("-" * 60)
        print("PERFORMANCE METRICS")
        print("-" * 60)
        print(f"Total Return: {m.get('total_return_pct', 0):.2f}%")
        print(f"CAGR: {m.get('cagr', 0):.2f}%")
        print(f"Volatility: {m.get('volatility', 0):.2f}%")
        print(f"Sharpe Ratio: {m.get('sharpe_ratio', 0):.2f}")
        print(f"Sortino Ratio: {m.get('sortino_ratio', 0):.2f}")
        print(f"Max Drawdown: {m.get('max_drawdown_pct', 0):.2f}%")
        print("-" * 60)
        print("TRADING STATISTICS")
        print("-" * 60)
        print(f"Total Trades: {m.get('num_trades', 0)}")
        print(f"Win Rate: {m.get('win_rate_pct', 0):.1f}%")
        print(f"Profit Factor: {m.get('profit_factor', 0):.2f}")
        print(f"Winning Trades: {m.get('num_winning_trades', 0)}")
        print(f"Losing Trades: {m.get('num_losing_trades', 0)}")
        print("=" * 60 + "\n")
