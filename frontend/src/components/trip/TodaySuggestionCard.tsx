import React from 'react';
import { Trip, Budget } from '@/types/trip';
import { buildTodaySuggestion } from '@/lib/suggestions';
import { Lightbulb, AlertTriangle, TrendingUp, CheckCircle } from 'lucide-react';
import { clsx } from 'clsx';

interface TodaySuggestionCardProps {
    trip: Trip;
    budget: Budget;
}

export const TodaySuggestionCard: React.FC<TodaySuggestionCardProps> = ({ trip, budget }) => {
    const suggestion = buildTodaySuggestion(trip, budget);

    if (!suggestion) return null;

    const getIcon = () => {
        switch (suggestion.type) {
            case 'budget-tight': return <AlertTriangle className="w-5 h-5 text-amber-600 dark:text-amber-400" />;
            case 'splurge': return <TrendingUp className="w-5 h-5 text-emerald-600 dark:text-emerald-400" />;
            default: return <CheckCircle className="w-5 h-5 text-blue-600 dark:text-blue-400" />;
        }
    };

    const getBgColor = () => {
        switch (suggestion.type) {
            case 'budget-tight': return 'bg-amber-50 dark:bg-amber-900/20 border-amber-100 dark:border-amber-800';
            case 'splurge': return 'bg-emerald-50 dark:bg-emerald-900/20 border-emerald-100 dark:border-emerald-800';
            default: return 'bg-blue-50 dark:bg-blue-900/20 border-blue-100 dark:border-blue-800';
        }
    };

    return (
        <div className={clsx("rounded-xl p-5 border mb-8", getBgColor())}>
            <div className="flex items-start gap-3">
                <div className="mt-0.5">{getIcon()}</div>
                <div>
                    <h3 className="font-semibold text-zinc-900 dark:text-zinc-100 mb-1">
                        {suggestion.title}
                    </h3>
                    <p className="text-sm text-zinc-700 dark:text-zinc-300 mb-3">
                        {suggestion.description}
                    </p>
                    <ul className="space-y-1">
                        {suggestion.bullets.map((bullet, i) => (
                            <li key={i} className="text-sm text-zinc-600 dark:text-zinc-400 flex items-center gap-2">
                                <span className="w-1 h-1 rounded-full bg-zinc-400" />
                                {bullet}
                            </li>
                        ))}
                    </ul>
                </div>
            </div>
        </div>
    );
};
