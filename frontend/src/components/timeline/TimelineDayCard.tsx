import React from 'react';
import { TimelineDay } from '@/types/trip';
import { TimelineEventItem } from './TimelineEventItem';

interface TimelineDayCardProps {
    day: TimelineDay;
}

export const TimelineDayCard: React.FC<TimelineDayCardProps> = ({ day }) => {
    const dateObj = new Date(day.date);
    const dayName = dateObj.toLocaleDateString('en-US', { weekday: 'short' });
    const dayNum = dateObj.getDate();
    const month = dateObj.toLocaleDateString('en-US', { month: 'short' });

    return (
        <div className="flex gap-4 mb-8">
            <div className="flex-shrink-0 w-14 text-center">
                <div className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">{dayName}</div>
                <div className="text-2xl font-bold text-zinc-900 dark:text-zinc-100 leading-none mt-1">{dayNum}</div>
                <div className="text-xs text-zinc-400 mt-1">{month}</div>
            </div>

            <div className="flex-1 bg-white dark:bg-zinc-900 rounded-xl shadow-sm border border-zinc-100 dark:border-zinc-800 p-4 relative">
                {/* Connector line to next day - visual only, tricky to implement perfectly without context of next item, 
            so we'll skip the vertical line for now or add it to the parent container */}

                {day.events.length > 0 ? (
                    <div className="flex flex-col">
                        {day.events.map(event => (
                            <TimelineEventItem key={event.id} event={event} />
                        ))}
                    </div>
                ) : (
                    <div className="text-sm text-zinc-400 italic py-2 text-center">
                        No events recorded
                    </div>
                )}
            </div>
        </div>
    );
};
