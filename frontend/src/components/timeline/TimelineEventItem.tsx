import React from 'react';
import { TimelineEvent } from '@/types/trip';
import { CreditCard, Star, FileText, Mic } from 'lucide-react';

interface TimelineEventItemProps {
    event: TimelineEvent;
}

export const TimelineEventItem: React.FC<TimelineEventItemProps> = ({ event }) => {
    const getIcon = () => {
        switch (event.type) {
            case 'transaction': return <CreditCard className="w-4 h-4 text-blue-500" />;
            case 'highlight': return <Star className="w-4 h-4 text-yellow-500" />;
            case 'summary': return <FileText className="w-4 h-4 text-gray-500" />;
            case 'limitless': return <Mic className="w-4 h-4 text-purple-500" />;
            default: return <div className="w-2 h-2 rounded-full bg-gray-400" />;
        }
    };

    const formatCurrency = (amount?: number) => {
        if (amount === undefined) return '';
        return new Intl.NumberFormat('ja-JP', { style: 'currency', currency: 'JPY' }).format(amount);
    };

    return (
        <div className="flex items-start gap-3 py-3 border-b border-zinc-100 dark:border-zinc-800 last:border-0">
            <div className="mt-1 p-1.5 bg-zinc-50 dark:bg-zinc-800 rounded-full border border-zinc-200 dark:border-zinc-700">
                {getIcon()}
            </div>
            <div className="flex-1 min-w-0">
                <div className="flex justify-between items-start">
                    <p className="text-sm font-medium text-zinc-900 dark:text-zinc-100 truncate">
                        {event.title}
                    </p>
                    {event.amount !== undefined && (
                        <span className="text-sm font-semibold text-zinc-900 dark:text-zinc-100 ml-2">
                            {formatCurrency(event.amount)}
                        </span>
                    )}
                </div>
                {event.description && (
                    <p className="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5 line-clamp-2">
                        {event.description}
                    </p>
                )}
                {event.category && (
                    <span className="inline-block mt-1 px-2 py-0.5 bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 text-[10px] rounded-full">
                        {event.category}
                    </span>
                )}
            </div>
        </div>
    );
};
