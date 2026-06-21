import React from "react";
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    Tooltip,
    Legend,
    CartesianGrid,
    ResponsiveContainer,
} from "recharts";

export default function ChartBox({ equity, drawdown }) {
    // Convert API format [{date: "2022-01-01", value: 12345}] to recharts data
    const equityData = equity.map((pt) => ({
        date: pt.date.slice(0, 10),
        equity: pt.value,
    }));
    const ddData = drawdown.map((pt) => ({
        date: pt.date.slice(0, 10),
        drawdown: pt.dd * 100, // percent
    }));

    return (
        <div className="grid md:grid-cols-2 gap-4">
            {/* Equity curve */}
            <div className="bg-white p-4 rounded shadow">
                <h2 className="font-semibold mb-2 text-center">Equity Curve</h2>
                <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={equityData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} />
                        <YAxis domain={["auto", "auto"]} />
                        <Tooltip />
                        <Legend />
                        <Line type="monotone" dataKey="equity" stroke="#4f46e5" dot={false} />
                    </LineChart>
                </ResponsiveContainer>
            </div>

            {/* Drawdown */}
            <div className="bg-white p-4 rounded shadow">
                <h2 className="font-semibold mb-2 text-center">Drawdown (%)</h2>
                <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={ddData}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" tickFormatter={(d) => d.slice(5)} />
                        <YAxis domain={[-100, 0]} tickFormatter={(v) => `${v}%`} />
                        <Tooltip />
                        <Legend />
                        <Line
                            type="monotone"
                            dataKey="drawdown"
                            stroke="#ef4444"
                            dot={false}
                        />
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}
