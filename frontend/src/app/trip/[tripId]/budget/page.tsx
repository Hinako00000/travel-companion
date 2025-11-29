import React from 'react';
import { Budget } from '@/types/trip';
import { ArrowLeft } from 'lucide-react';
import Link from 'next/link';

// Mock data
const MOCK_BUDGET: Budget = {
    trip_id: 'trip-001',
    total: 150000,
    spent: 45000,
    remaining: 105000,
    categories: [
        { name: 'Food', planned: 50000, actual: 15000 },
        { name: 'Transport', planned: 30000, actual: 8000 },
        { name: 'Accommodation', planned: 50000, actual: 20000 },
        { name: 'Shopping', planned: 20000, actual: 2000 },
    ]
};

export default function BudgetPage({ params }: { params: { tripId: string } }) {
    const formatCurrency = (amount: number) => {
        return new Intl.NumberFormat('ja-JP', { style: 'currency', currency: 'JPY' }).format(amount);
    };

    return (
        <div className="min-h-screen bg-zinc-50 dark:bg-black pb-20">
            <div className="max-w-3xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
                <div className="mb-6">
                    <Link href={`/trip/${params.tripId}`} className="inline-flex items-center text-sm text-zinc-500 hover:text-zinc-900 dark:hover:text-zinc-100 transition-colors">
                        <ArrowLeft className="w-4 h-4 mr-1" />
                        Back to Dashboard
                    </Link>
                    <h1 className="text-2xl font-bold text-zinc-900 dark:text-zinc-100 mt-4">Budget Overview</h1>
                </div>

                <div className="bg-white dark:bg-zinc-900 rounded-xl p-6 shadow-sm border border-zinc-100 dark:border-zinc-800 mb-8">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                        <div className="text-center p-4 bg-zinc-50 dark:bg-zinc-800/50 rounded-lg">
                            <div className="text-sm text-zinc-500 mb-1">Planned Total</div>
                            <div className="text-2xl font-bold text-zinc-900 dark:text-zinc-100">{formatCurrency(MOCK_BUDGET.total)}</div>
                        </div>
                        <div className="text-center p-4 bg-zinc-50 dark:bg-zinc-800/50 rounded-lg">
                            <div className="text-sm text-zinc-500 mb-1">Actual Spent</div>
                            <div className="text-2xl font-bold text-zinc-900 dark:text-zinc-100">{formatCurrency(MOCK_BUDGET.spent)}</div>
                        </div>
                        <div className="text-center p-4 bg-emerald-50 dark:bg-emerald-900/20 rounded-lg border border-emerald-100 dark:border-emerald-800">
                            <div className="text-sm text-emerald-600 dark:text-emerald-400 mb-1">Remaining</div>
                            <div className="text-2xl font-bold text-emerald-700 dark:text-emerald-400">{formatCurrency(MOCK_BUDGET.remaining)}</div>
                        </div>
                    </div>
                </div>

                <div className="space-y-4">
                    <h2 className="text-lg font-semibold text-zinc-900 dark:text-zinc-100">Category Breakdown</h2>
                    {MOCK_BUDGET.categories.map((cat) => {
                        const percent = Math.min(100, (cat.actual / cat.planned) * 100);
                        return (
                            <div key={cat.name} className="bg-white dark:bg-zinc-900 rounded-xl p-4 shadow-sm border border-zinc-100 dark:border-zinc-800">
                                <div className="flex justify-between items-center mb-2">
                                    <div className="font-medium text-zinc-900 dark:text-zinc-100">{cat.name}</div>
                                    <div className="text-sm text-zinc-500">
                                        <span className="font-semibold text-zinc-900 dark:text-zinc-100">{formatCurrency(cat.actual)}</span>
                                        <span className="mx-1">/</span>
                                        {formatCurrency(cat.planned)}
                                    </div>
                                </div>
                                <div className="w-full h-2 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                                    <div
                                        className={`h-full rounded-full ${percent > 100 ? 'bg-red-500' : percent > 80 ? 'bg-amber-500' : 'bg-blue-500'}`}
                                        style={{ width: `${percent}%` }}
                                    />
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}
