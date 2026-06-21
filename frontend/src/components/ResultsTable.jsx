import React from "react";

export default function ResultsTable({ result }) {
    const { metrics, top_winners, top_losers, portfolio_history } = result;

    const downloadCsv = () => {
        const rows = [
            ["Date", "Equity"],
            ...result.equity_curve.map((r) => [r.date, r.value]),
        ];
        const csvContent = rows.map((e) => e.join(",")).join("\n");
        const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", "equity_curve.csv");
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    return (
        <section className="mt-6 bg-white p-4 rounded shadow">
            <h2 className="text-xl font-semibold mb-3">Performance Summary</h2>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
                <div className="p-2 border rounded">
                    <span className="block text-sm text-gray-500">CAGR</span>
                    <span className="block text-lg font-medium">{metrics.cagr * 100}%</span>
                </div>
                <div className="p-2 border rounded">
                    <span className="block text-sm text-gray-500">Sharpe</span>
                    <span className="block text-lg font-medium">{metrics.sharpe}</span>
                </div>
                <div className="p-2 border rounded">
                    <span className="block text-sm text-gray-500">Max Drawdown</span>
                    <span className="block text-lg font-medium">
                        {metrics.max_drawdown * 100}%
                    </span>
                </div>
                <div className="p-2 border rounded">
                    <button
                        onClick={downloadCsv}
                        className="mt-2 w-full bg-green-600 text-white py-1 rounded hover:bg-green-700"
                    >
                        Export Equity CSV
                    </button>
                </div>
            </div>

            {/* Winners / Losers */}
            <div className="grid md:grid-cols-2 gap-4">
                <div>
                    <h3 className="font-medium mb-2">Top 5 Winners</h3>
                    <table className="w-full table-auto border">
                        <thead className="bg-gray-100">
                            <tr>
                                <th className="px-2 py-1">Ticker</th>
                                <th className="px-2 py-1">Return</th>
                            </tr>
                        </thead>
                        <tbody>
                            {Object.entries(top_winners).map(([tic, ret]) => (
                                <tr key={tic}>
                                    <td className="border px-2 py-1">{tic}</td>
                                    <td className="border px-2 py-1">{(ret * 100).toFixed(2)}%</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>

                <div>
                    <h3 className="font-medium mb-2">Top 5 Losers</h3>
                    <table className="w-full table-auto border">
                        <thead className="bg-gray-100">
                            <tr>
                                <th className="px-2 py-1">Ticker</th>
                                <th className="px-2 py-1">Return</th>
                            </tr>
                        </thead>
                        <tbody>
                            {Object.entries(top_losers).map(([tic, ret]) => (
                                <tr key={tic}>
                                    <td className="border px-2 py-1">{tic}</td>
                                    <td className="border px-2 py-1">{(ret * 100).toFixed(2)}%</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Optional: show first few rebalance logs */}
            <details className="mt-4">
                <summary className="cursor-pointer font-medium">
                    Show first 3 rebalance logs
                </summary>
                <pre className="bg-gray-50 p-2 rounded overflow-x-auto text-sm">
                    {JSON.stringify(portfolio_history.slice(0, 3), null, 2)}
                </pre>
            </details>
        </section>
    );
}
