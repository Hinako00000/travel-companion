import React from 'react';
import Link from 'next/link';
import { Trip, Budget } from '@/types/trip';
import { Calendar, Wallet, Users, ArrowRight } from 'lucide-react';
import { clsx } from 'clsx';

interface TripOverviewCardProps {
    trip: Trip;
    budget: Budget;
}

export const TripOverviewCard: React.FC<TripOverviewCardProps> = ({ trip, budget }) => {
    const startDate = new Date(trip.dates.start);
    const endDate = new Date(trip.dates.end);
    const today = new Date();

    // Calculate remaining days
    const timeDiff = endDate.getTime() - today.getTime();
    const daysRemaining = Math.ceil(timeDiff / (1000 * 3600 * 24));
    const isOngoing = today >= startDate && today <= endDate;

    // Format currency
    const formatCurrency = (amount: number) => {
        return new Intl.NumberFormat('ja-JP', { style: 'currency', currency: 'JPY' }).format(amount);
    };

    const percentUsed = Math.min(100, Math.max(0, (budget.spent / budget.total) * 100));

    return (
        <div className="bg-white dark:bg-zinc-900 rounded-2xl p-6 shadow-sm border border-zinc-100 dark:border-zinc-800">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
                <div>
                    <h1 className="text-3xl font-bold text-zinc-900 dark:text-zinc-100 tracking-tight">
                        {trip.destination}
                    </h1>
                    <div className="flex items-center gap-2 text-zinc-500 dark:text-zinc-400 mt-1">
                        <Calendar className="w-4 h-4" />
                        <span className="text-sm">
                            {trip.dates.start} - {trip.dates.end}
                        </span>
                        {isOngoing && (
                            <span className="ml-2 px-2 py-0.5 bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400 text-xs rounded-full font-medium">
                                {daysRemaining} days left
                            </span>
                        )}
                    </div>
                </div>

                {trip.companions && trip.companions.length > 0 && (
                    <div className="flex -space-x-2">
                        {trip.companions.map((companion, i) => (
                            <div key={i} className="w-8 h-8 rounded-full bg-zinc-200 dark:bg-zinc-700 flex items-center justify-center border-2 border-white dark:border-zinc-900 text-xs font-medium">
                                {companion.charAt(0)}
                            </div>
                        ))}
                    </div>
                )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="col-span-2">
                    <div className="flex justify-between items-end mb-2">
                        <div className="flex items-center gap-2 text-zinc-600 dark:text-zinc-300 font-medium">
                            <Wallet className="w-4 h-4" />
                            <span>Budget</span>
                        </div>
                        <div className="text-right">
                            <span className="text-2xl font-bold text-zinc-900 dark:text-zinc-100">
                                {formatCurrency(budget.remaining)}
                            </span>
                            <span className="text-sm text-zinc-500 dark:text-zinc-400 ml-1">
                                remaining
                            </span>
                        </div>
                    </div>

                    <div className="w-full h-3 bg-zinc-100 dark:bg-zinc-800 rounded-full overflow-hidden">
                        <div
                            className={clsx(
                                "h-full rounded-full transition-all duration-500",
                                percentUsed > 90 ? "bg-red-500" : percentUsed > 75 ? "bg-amber-500" : "bg-emerald-500"
                            )}
                            style={{ width: `${percentUsed}%` }}
                        />
                    </div>
                    <div className="flex justify-between text-xs text-zinc-400 mt-1">
                        <span>{formatCurrency(budget.spent)} used</span>
                        <span>Total: {formatCurrency(budget.total)}</span>
                    </div>
                </div>

                <div className="flex flex-col justify-center gap-2">
                    <Link href={`/trip/${trip.id}/budget`} className="w-full">
                        <button className="w-full py-2 px-4 bg-zinc-100 hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-lg text-sm font-medium transition-colors flex items-center justify-between group">
                            View Budget
                            <ArrowRight className="w-4 h-4 text-zinc-400 group-hover:text-zinc-600 dark:group-hover:text-zinc-300" />
                        </button>
                    </Link>
                    <Link href={`/trip/${trip.id}/transactions`} className="w-full">
                        <button className="w-full py-2 px-4 bg-zinc-100 hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-lg text-sm font-medium transition-colors flex items-center justify-between group">
                            Transactions
                            <ArrowRight className="w-4 h-4 text-zinc-400 group-hover:text-zinc-600 dark:group-hover:text-zinc-300" />
                        </button>
                    </Link>
                    <Link href={`/trip/${trip.id}/chat`} className="w-full">
                        <button className="w-full py-2 px-4 bg-zinc-100 hover:bg-zinc-200 dark:bg-zinc-800 dark:hover:bg-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-lg text-sm font-medium transition-colors flex items-center justify-between group">
                            Chat with AI
                            <ArrowRight className="w-4 h-4 text-zinc-400 group-hover:text-zinc-600 dark:group-hover:text-zinc-300" />
                        </button>
                    </Link>
                </div>
            </div>
        </div>
    );
};
