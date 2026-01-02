"""Portfolio Persistence - Save/Load to JSON."""

from pathlib import Path
from typing import List, Optional
import json

from .portfolio import VirtualPortfolio


class PortfolioPersistence:
    """Handles saving and loading portfolio state."""

    def __init__(self, storage_dir: Path = None):
        """
        Initialize persistence handler.

        Args:
            storage_dir: Directory to store portfolio files
        """
        if storage_dir is None:
            storage_dir = Path("./paper_trading_data")
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _get_filepath(self, portfolio_id: str) -> Path:
        """Get filepath for a portfolio."""
        return self.storage_dir / f"{portfolio_id}.json"

    def save(self, portfolio: VirtualPortfolio) -> Path:
        """
        Save portfolio state to disk.

        Args:
            portfolio: Portfolio to save

        Returns:
            Path to saved file
        """
        filepath = self._get_filepath(portfolio.portfolio_id)
        data = portfolio.to_dict()

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

        return filepath

    def load(self, portfolio_id: str) -> Optional[VirtualPortfolio]:
        """
        Load portfolio state from disk.

        Args:
            portfolio_id: ID of portfolio to load

        Returns:
            Loaded portfolio or None if not found
        """
        filepath = self._get_filepath(portfolio_id)

        if not filepath.exists():
            return None

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return VirtualPortfolio.from_dict(data)

    def exists(self, portfolio_id: str) -> bool:
        """Check if a portfolio exists."""
        return self._get_filepath(portfolio_id).exists()

    def list_portfolios(self) -> List[str]:
        """
        List all saved portfolio IDs.

        Returns:
            List of portfolio IDs
        """
        portfolios = []
        for filepath in self.storage_dir.glob("*.json"):
            portfolios.append(filepath.stem)
        return sorted(portfolios)

    def delete(self, portfolio_id: str) -> bool:
        """
        Delete a saved portfolio.

        Args:
            portfolio_id: ID of portfolio to delete

        Returns:
            True if deleted, False if not found
        """
        filepath = self._get_filepath(portfolio_id)
        if filepath.exists():
            filepath.unlink()
            return True
        return False

    def export_transactions_csv(self, portfolio: VirtualPortfolio, filepath: Path) -> None:
        """
        Export portfolio transactions to CSV.

        Args:
            portfolio: Portfolio to export
            filepath: Path for CSV file
        """
        import csv

        transactions = portfolio.transaction_history

        if not transactions:
            print("No transactions to export")
            return

        fieldnames = [
            'timestamp', 'id', 'ticker', 'side', 'quantity',
            'price', 'value', 'transaction_cost', 'realized_pnl',
            'cash_after', 'reasoning'
        ]

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for t in transactions:
                writer.writerow(t)

        print(f"Exported {len(transactions)} transactions to {filepath}")

    def export_positions_csv(self, portfolio: VirtualPortfolio, filepath: Path) -> None:
        """
        Export current positions to CSV.

        Args:
            portfolio: Portfolio to export
            filepath: Path for CSV file
        """
        import csv

        if not portfolio.positions:
            print("No positions to export")
            return

        fieldnames = [
            'ticker', 'quantity', 'avg_cost', 'cost_basis',
            'realized_pnl', 'first_purchase_date', 'last_update_date'
        ]

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for ticker, pos in portfolio.positions.items():
                row = pos.to_dict()
                row['cost_basis'] = pos.cost_basis
                writer.writerow(row)

        print(f"Exported {len(portfolio.positions)} positions to {filepath}")
