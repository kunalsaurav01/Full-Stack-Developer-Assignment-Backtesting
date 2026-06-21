import React from "react";
import { useForm, Controller } from "react-hook-form";

export default function BacktestForm({ tickers, onRun, loading }) {
    const {
        register,
        handleSubmit,
        control,
        formState: { errors },
    } = useForm({
        defaultValues: {
            start_date: "2020-01-01",
            end_date: "2023-12-31",
            rebalance: "monthly",
            portfolio_size: 20,
            market_cap_min: "",
            market_cap_max: "",
            roce_min: "",
            pat_min: "",
            rankings: [{ metric: "roce", ascending: false }],
            weighting: "equal",
            metric_name: "",
            initial_capital: 1000000,
        },
    });

    const onSubmit = (data) => {
        // convert numeric strings to numbers, remove empty filters
        const payload = {
            ...data,
            portfolio_size: Number(data.portfolio_size),
            initial_capital: Number(data.initial_capital),
            filters: {
                market_cap_min: data.market_cap_min ? Number(data.market_cap_min) : null,
                market_cap_max: data.market_cap_max ? Number(data.market_cap_max) : null,
                roce_min: data.roce_min ? Number(data.roce_min) : null,
                pat_min: data.pat_min ? Number(data.pat_min) : null,
            },
            rankings: data.rankings.map((r) => ({
                metric: r.metric,
                ascending: r.ascending,
            })),
        };
        onRun(payload);
    };

    return (
        <form
            className="grid grid-cols-1 md:grid-cols-2 gap-4 bg-white p-4 rounded shadow"
            onSubmit={handleSubmit(onSubmit)}
        >
            {/* 👉 Date range */}
            <div>
                <label className="block font-medium">Start date</label>
                <input
                    type="date"
                    {...register("start_date", { required: true })}
                    className="input"
                />
            </div>
            <div>
                <label className="block font-medium">End date</label>
                <input
                    type="date"
                    {...register("end_date", { required: true })}
                    className="input"
                />
            </div>

            {/* 👉 Rebalance frequency */}
            <div>
                <label className="block font-medium">Rebalance</label>
                <select {...register("rebalance")} className="input">
                    <option value="daily">Daily</option>
                    <option value="monthly" defaultChecked>
                        Monthly
                    </option>
                    <option value="quarterly">Quarterly</option>
                    <option value="yearly">Yearly</option>
                </select>
            </div>

            {/* 👉 Portfolio size */}
            <div>
                <label className="block font-medium">Portfolio size</label>
                <input
                    type="number"
                    {...register("portfolio_size", { min: 1, max: 100 })}
                    className="input"
                />
            </div>

            {/* 👉 Filters */}
            <div className="col-span-2 grid grid-cols-2 gap-2">
                <div>
                    <label className="block font-medium">
                        Market‑Cap min (₹ Cr)
                    </label>
                    <input
                        type="number"
                        step="0.1"
                        {...register("market_cap_min")}
                        className="input"
                    />
                </div>
                <div>
                    <label className="block font-medium">
                        Market‑Cap max (₹ Cr)
                    </label>
                    <input
                        type="number"
                        step="0.1"
                        {...register("market_cap_max")}
                        className="input"
                    />
                </div>
                <div>
                    <label className="block font-medium">ROCE min (%)</label>
                    <input
                        type="number"
                        step="0.1"
                        {...register("roce_min")}
                        className="input"
                    />
                </div>
                <div>
                    <label className="block font-medium">PAT min</label>
                    <input
                        type="number"
                        step="0.1"
                        {...register("pat_min")}
                        className="input"
                    />
                </div>
            </div>

            {/* 👉 Ranking (single metric, you can extend later) */}
            <div className="col-span-2">
                <label className="block font-medium">Ranking metric</label>
                <select {...register("rankings.0.metric")} className="input">
                    <option value="roce">ROCE</option>
                    <option value="roe">ROE</option>
                    <option value="pe">PE (ascending)</option>
                    <option value="pb">PB (ascending)</option>
                </select>
                <label className="inline-flex items-center ml-4">
                    <input
                        type="checkbox"
                        {...register("rankings.0.ascending")}
                        className="mr-1"
                    />
                    Ascending (lower is better)
                </label>
            </div>

            {/* 👉 Weighting */}
            <div>
                <label className="block font-medium">Weighting method</label>
                <select {...register("weighting")} className="input">
                    <option value="equal">Equal‑weighted</option>
                    <option value="market_cap">Market‑Cap weighted</option>
                    <option value="metric">Metric‑weighted</option>
                </select>
            </div>
            {/** show extra field only when metric weighting selected **/}
            <div>
                <label className="block font-medium">
                    Metric for weighting (e.g. roce)
                </label>
                <input
                    type="text"
                    placeholder="required if metric weighting"
                    {...register("metric_name")}
                    className="input"
                />
            </div>

            {/* 👉 Initial capital */}
            <div>
                <label className="block font-medium">Initial capital (₹)</label>
                <input
                    type="number"
                    {...register("initial_capital", { min: 1 })}
                    className="input"
                />
            </div>

            {/* 👉 Submit */}
            <div className="col-span-2 flex justify-end">
                <button
                    type="submit"
                    disabled={loading}
                    className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
                >
                    {loading ? "Running…" : "Run Backtest"}
                </button>
            </div>
        </form>
    );
}

/* Tailwind tiny helper */
const inputClass = "w-full border rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-blue-400";
